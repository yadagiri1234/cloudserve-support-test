"""Ingest stage: normalise a raw ticket record into a NormalisedTicket.

Requirements 2.1-2.8. ``normalise`` never raises, whatever the input.
"""

from __future__ import annotations

import re
import uuid
from dataclasses import dataclass
from typing import Any

KNOWN_CHANNELS = ("email", "chat", "docs_comment", "forum")

DEFAULT_SUBJECT = ""
DEFAULT_CUSTOMER_TIER = "standard"
DEFAULT_CUSTOMER_REGION = "unknown"
DEFAULT_LANGUAGE_FLUENCY = "unknown"

# C0/C1 control characters except tab, newline and carriage return.
_CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]")


@dataclass
class NormalisedTicket:
    ticket_id: str
    channel: str  # email|chat|docs_comment|forum|unknown
    raw_channel: str | None  # original value if unrecognised, else None
    subject: str
    body: str
    received_at: str
    customer_id: str
    customer_tier: str
    customer_region: str
    language_fluency: str
    raw_text: str  # original body text, unchanged
    is_empty: bool
    is_malformed: bool
    id_was_generated: bool


def _clean_text(value: Any) -> str:
    """Return ``value`` as text with control characters removed and invalid
    Unicode replaced. Never raises."""
    try:
        text = value if isinstance(value, str) else str(value)
    except Exception:
        return ""
    try:
        text = text.encode("utf-8", "replace").decode("utf-8", "replace")
    except Exception:
        text = "".join(ch for ch in text if not 0xD800 <= ord(ch) <= 0xDFFF)
    return _CONTROL_CHARS.sub("", text)


def _field(record: dict, key: str, default: str) -> str:
    value = record.get(key)
    if value is None:
        return default
    text = _clean_text(value).strip()
    return text if text else default


def _generated_id() -> str:
    return f"GEN-{uuid.uuid4().hex[:12]}"


def _raw_text_of(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    try:
        return str(value)
    except Exception:
        return ""


def normalise(raw_record: object) -> NormalisedTicket:
    """Normalise one raw ticket record. Never raises."""
    try:
        return _normalise(raw_record)
    except Exception:  # defensive: ingest must not take down the batch
        return _malformed_placeholder(raw_record)


def _malformed_placeholder(raw_record: object) -> NormalisedTicket:
    try:
        raw_text = _clean_text(raw_record)
    except Exception:
        raw_text = ""
    return NormalisedTicket(
        ticket_id=_generated_id(),
        channel="unknown",
        raw_channel=None,
        subject=DEFAULT_SUBJECT,
        body="",
        received_at="",
        customer_id="",
        customer_tier=DEFAULT_CUSTOMER_TIER,
        customer_region=DEFAULT_CUSTOMER_REGION,
        language_fluency=DEFAULT_LANGUAGE_FLUENCY,
        raw_text=raw_text,
        is_empty=False,
        is_malformed=True,
        id_was_generated=True,
    )


def _normalise(raw_record: object) -> NormalisedTicket:
    if not isinstance(raw_record, dict):
        return _malformed_placeholder(raw_record)

    raw_id = raw_record.get("ticket_id")
    ticket_id = _clean_text(raw_id).strip() if raw_id is not None else ""
    id_was_generated = not ticket_id
    if id_was_generated:
        ticket_id = _generated_id()

    raw_channel_value = raw_record.get("channel")
    if isinstance(raw_channel_value, str) and raw_channel_value in KNOWN_CHANNELS:
        channel, raw_channel = raw_channel_value, None
    else:
        channel = "unknown"
        raw_channel = None if raw_channel_value is None else _raw_text_of(raw_channel_value)

    raw_text = _raw_text_of(raw_record.get("body"))
    body = _clean_text(raw_text)

    return NormalisedTicket(
        ticket_id=ticket_id,
        channel=channel,
        raw_channel=raw_channel,
        subject=_field(raw_record, "subject", DEFAULT_SUBJECT),
        body=body,
        received_at=_field(raw_record, "received_at", ""),
        customer_id=_field(raw_record, "customer_id", ""),
        customer_tier=_field(raw_record, "customer_tier", DEFAULT_CUSTOMER_TIER),
        customer_region=_field(raw_record, "customer_region", DEFAULT_CUSTOMER_REGION),
        language_fluency=_field(raw_record, "language_fluency", DEFAULT_LANGUAGE_FLUENCY),
        raw_text=raw_text,
        is_empty=not body.strip(),
        is_malformed=False,
        id_was_generated=id_was_generated,
    )
