"""LLM provider layer: OpenRouter primary, Groq fallback, offline signalling.

Requirements 9.1-9.8, 10.1, 10.7. Keys are read only from environment variables.
The HTTP transport is injectable (``httpx.BaseTransport``) so tests never touch the network.
"""

from __future__ import annotations

import hashlib
import logging
import os
import random
import threading
import time
from dataclasses import dataclass, field
from typing import Callable

import httpx

from src import config
from src.metrics import OFFLINE_MODE, PROVIDER_FAILURES

logger = logging.getLogger(__name__)

PROVIDER_ENDPOINTS: dict[str, str] = {
    "openrouter": "https://openrouter.ai/api/v1/chat/completions",
    "groq": "https://api.groq.com/openai/v1/chat/completions",
}
PROVIDER_KEY_ENV: dict[str, str] = {
    "openrouter": "OPENROUTER_API_KEY",
    "groq": "GROQ_API_KEY",
}

BACKOFF_BASE_SECONDS = 1.0
BACKOFF_MAX_SECONDS = 30.0
RETRY_AFTER_MAX_SECONDS = 60.0


class ProviderUnavailableError(Exception):
    """Raised when no provider produced a response (caller degrades to offline)."""

    def __init__(self, description: str, failures: list[str] | None = None) -> None:
        super().__init__(description)
        self.description = description
        self.failures = list(failures or [])


class OfflineModeError(ProviderUnavailableError):
    """Raised when no API key is configured for either provider."""


class _ProviderCallError(Exception):
    """One provider failed after its own retries (internal)."""


@dataclass
class LLMResult:
    text: str
    provider: str
    model: str
    cached: bool = False
    failures: list[str] = field(default_factory=list)

    @property
    def failure_description(self) -> str:
        return "; ".join(self.failures)


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8", "replace")).hexdigest()


class LLMClient:
    def __init__(
        self,
        provider: str | None = None,
        fallback_provider: str | None = None,
        timeout_s: float | None = None,
        max_retries: int | None = None,
        *,
        models: dict[str, str] | None = None,
        enable_cache: bool | None = None,
        transport: httpx.BaseTransport | None = None,
        sleep: Callable[[float], None] = time.sleep,
        rng: random.Random | None = None,
    ) -> None:
        self.provider = (provider or config.LLM_PROVIDER).lower()
        self.fallback_provider = (fallback_provider or config.LLM_FALLBACK_PROVIDER).lower()
        self.timeout_s = config.LLM_TIMEOUT_SECONDS if timeout_s is None else timeout_s
        self.max_retries = config.LLM_MAX_RETRIES if max_retries is None else max_retries
        self.models = {
            "openrouter": config.MODEL_NAME,
            "groq": config.FALLBACK_MODEL_NAME,
            **(models or {}),
        }
        self.cache_enabled = config.ENABLE_RESPONSE_CACHE if enable_cache is None else enable_cache
        self._transport = transport
        self._sleep = sleep
        self._rng = rng or random.Random()
        self._cache: dict[tuple, str] = {}
        self._cache_lock = threading.Lock()
        self.last_failure_description: str = ""
        self.offline_cause: str | None = None
        self._refresh_mode()

    # --- configuration ------------------------------------------------------------------

    @classmethod
    def from_env(cls, **kwargs) -> "LLMClient":
        return cls(**kwargs)

    def api_key(self, provider: str) -> str:
        env_name = PROVIDER_KEY_ENV.get(provider)
        if not env_name:
            return ""
        value = os.environ.get(env_name, "").strip()
        # Empty or template placeholder (your-...-here) counts as no key configured.
        return "" if config.is_placeholder_key(value) else value

    def model_for(self, provider: str) -> str:
        return self.models.get(provider, config.MODEL_NAME)

    def _usable(self, provider: str) -> bool:
        return provider in PROVIDER_ENDPOINTS and bool(self.api_key(provider))

    def _refresh_mode(self) -> bool:
        """Recompute Offline_Mode (no usable key for either provider); set the gauge."""
        offline = not (self._usable(self.provider) or self._usable(self.fallback_provider))
        if offline:
            cause = (
                f"no usable API key (missing, empty or placeholder value) for providers '{self.provider}' "
                f"({PROVIDER_KEY_ENV.get(self.provider, 'unknown provider')}) or "
                f"'{self.fallback_provider}' "
                f"({PROVIDER_KEY_ENV.get(self.fallback_provider, 'unknown provider')})"
            )
            if self.offline_cause != cause:
                logger.warning("Entering Offline_Mode: %s", cause)
            self.offline_cause = cause
        else:
            self.offline_cause = None
        OFFLINE_MODE.set(1 if offline else 0)
        return offline

    @property
    def is_offline(self) -> bool:
        return self._refresh_mode()

    # --- cache --------------------------------------------------------------------------

    def cache_key(self, provider: str, prompt_version: str, prompt: str) -> tuple:
        return (provider, self.model_for(provider), prompt_version, _sha256(prompt))

    # --- public API ---------------------------------------------------------------------

    def complete(
        self,
        prompt: str,
        *,
        cache_key: tuple | None = None,
        prompt_version: str = "",
    ) -> str:
        """Return the completion text. Raises ``ProviderUnavailableError`` when both
        providers fail and ``OfflineModeError`` when no key is configured."""
        return self.complete_detailed(
            prompt, cache_key=cache_key, prompt_version=prompt_version
        ).text

    def complete_detailed(
        self,
        prompt: str,
        *,
        cache_key: tuple | None = None,
        prompt_version: str = "",
    ) -> LLMResult:
        """Like ``complete`` but returns provider, model, cache flag and failure notes.

        ``cache_key`` (optional) is a ``(provider, model, prompt_version, input_hash)``
        tuple that overrides the key built for the *primary* provider; the fallback key is
        always derived from the prompt.
        """
        self.last_failure_description = ""
        if self._refresh_mode():
            self.last_failure_description = f"offline mode: {self.offline_cause}"
            raise OfflineModeError(self.last_failure_description)

        failures: list[str] = []
        candidates = [self.provider]
        if self.fallback_provider != self.provider:
            candidates.append(self.fallback_provider)

        keys = {
            provider: (
                cache_key
                if (cache_key is not None and index == 0)
                else self.cache_key(provider, prompt_version, prompt)
            )
            for index, provider in enumerate(candidates)
        }
        if self.cache_enabled:
            # Repeat runs reuse a stored response from either provider without any call.
            for provider in candidates:
                if not self._usable(provider):
                    continue
                with self._cache_lock:
                    hit = self._cache.get(keys[provider])
                if hit is not None:
                    return LLMResult(hit, provider, self.model_for(provider), True)

        for provider in candidates:
            key = keys[provider]
            if not self._usable(provider):
                failures.append(f"{provider}: not configured (no API key or unknown provider)")
                continue
            try:
                text = self._call_with_retries(provider, prompt)
            except _ProviderCallError as exc:
                PROVIDER_FAILURES.labels(provider=provider).inc()
                note = f"{provider}: {exc}"
                failures.append(note)
                logger.warning("LLM provider failure (%s)", note)
                continue
            if self.cache_enabled:
                with self._cache_lock:
                    self._cache[key] = text
            if failures:
                self.last_failure_description = "; ".join(failures) + f"; served by {provider}"
            return LLMResult(text, provider, self.model_for(provider), False, failures)

        self.last_failure_description = "; ".join(failures) or "no provider available"
        raise ProviderUnavailableError(
            f"all providers failed: {self.last_failure_description}", failures
        )

    # --- internals ----------------------------------------------------------------------

    def _backoff_delay(self, attempt: int, response: httpx.Response) -> float:
        retry_after = response.headers.get("Retry-After")
        if retry_after:
            try:
                return max(0.0, min(float(retry_after), RETRY_AFTER_MAX_SECONDS))
            except ValueError:
                pass
        base = min(BACKOFF_MAX_SECONDS, BACKOFF_BASE_SECONDS * (2**attempt))
        return base + self._rng.uniform(0, base / 2)

    def _call_with_retries(self, provider: str, prompt: str) -> str:
        """Call one provider; retry on 429 up to ``max_retries``. Raises
        ``_ProviderCallError`` on exhaustion, timeout, 5xx, transport or other errors."""
        payload = {
            "model": self.model_for(provider),
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0,
        }
        headers = {
            "Authorization": f"Bearer {self.api_key(provider)}",
            "Content-Type": "application/json",
        }
        url = PROVIDER_ENDPOINTS[provider]
        attempt = 0
        with httpx.Client(transport=self._transport, timeout=self.timeout_s) as client:
            while True:
                try:
                    response = client.post(url, json=payload, headers=headers)
                except httpx.TimeoutException:
                    raise _ProviderCallError(f"timeout after {self.timeout_s}s") from None
                except httpx.HTTPError as exc:
                    raise _ProviderCallError(f"transport error ({type(exc).__name__})") from None

                status = response.status_code
                if status == 429:
                    if attempt >= self.max_retries:
                        raise _ProviderCallError(
                            f"rate limited (HTTP 429), retries exhausted after {attempt}"
                        )
                    self._sleep(self._backoff_delay(attempt, response))
                    attempt += 1
                    continue
                if status in (401, 403):
                    # Authentication failure: retrying cannot help; fail over immediately.
                    raise _ProviderCallError(f"authentication rejected (HTTP {status})")
                if status >= 500:
                    raise _ProviderCallError(f"server error (HTTP {status})")
                if status >= 400:
                    raise _ProviderCallError(f"request rejected (HTTP {status})")
                return self._parse(response)

    @staticmethod
    def _parse(response: httpx.Response) -> str:
        try:
            content = response.json()["choices"][0]["message"]["content"]
        except (ValueError, KeyError, IndexError, TypeError):
            raise _ProviderCallError("malformed response body") from None
        if not isinstance(content, str):
            raise _ProviderCallError("malformed response body")
        return content
