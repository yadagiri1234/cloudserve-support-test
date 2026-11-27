"""Prometheus metric definitions (Requirement 14.2-14.4).

All metrics live in a dedicated ``REGISTRY`` rather than the global default registry, so
re-importing or reloading this module in tests never raises a duplicate-registration
error. The API ``/metrics`` endpoint must serve ``render_metrics()`` (or call
``generate_latest(REGISTRY)``).
"""

from __future__ import annotations

from prometheus_client import (
    CONTENT_TYPE_LATEST,
    CollectorRegistry,
    Counter,
    Gauge,
    Histogram,
    generate_latest,
)

REGISTRY: CollectorRegistry = CollectorRegistry(auto_describe=True)

# Tickets by channel and outcome (auto_respond | escalate | block), covering the
# processed / auto-responded / escalated / blocked counters of Requirement 14.2.
TICKETS = Counter(
    "tickets_processed_total",
    "Tickets processed, by channel and outcome (auto_respond, escalate, block).",
    ["channel", "outcome"],
    registry=REGISTRY,
)

GUARDRAIL_BLOCKS = Counter(
    "guardrail_blocks_total",
    "Guardrail activations (failed checks), by guardrail name.",
    ["guardrail"],
    registry=REGISTRY,
)

PII_DETECTIONS = Counter(
    "pii_detections_total",
    "PII detections in generated answers.",
    registry=REGISTRY,
)

PROVIDER_FAILURES = Counter(
    "provider_failures_total",
    "LLM provider failures or fallbacks, by provider.",
    ["provider"],
    registry=REGISTRY,
)

DECISION_LOG_WRITE_FAILURES = Counter(
    "decision_log_write_failures_total",
    "Decision_Log writes that failed after the single retry.",
    registry=REGISTRY,
)
LOG_WRITE_FAILURES = DECISION_LOG_WRITE_FAILURES  # alias used in design.md

LATENCY = Histogram(
    "ticket_processing_seconds",
    "End-to-end ticket processing latency in seconds.",
    buckets=(0.1, 0.25, 0.5, 1, 2, 3, 5, 7, 10),
    registry=REGISTRY,
)

CONFIDENCE = Histogram(
    "classification_confidence",
    "Distribution of classifier confidence scores.",
    buckets=(0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0),
    registry=REGISTRY,
)

KILL_SWITCH_ACTIVE = Gauge(
    "kill_switch_active",
    "1 while the kill switch is active, else 0.",
    registry=REGISTRY,
)
KILL_SWITCH_STATE = KILL_SWITCH_ACTIVE  # alias used in design.md

OFFLINE_MODE = Gauge(
    "offline_mode_active",
    "1 while the system runs in Offline_Mode, else 0.",
    registry=REGISTRY,
)
OFFLINE_MODE_STATE = OFFLINE_MODE  # alias used in design.md


def render_metrics() -> bytes:
    """Return the Prometheus text exposition for this module's registry."""
    return generate_latest(REGISTRY)


__all__ = [
    "CONFIDENCE",
    "CONTENT_TYPE_LATEST",
    "DECISION_LOG_WRITE_FAILURES",
    "GUARDRAIL_BLOCKS",
    "KILL_SWITCH_ACTIVE",
    "KILL_SWITCH_STATE",
    "LATENCY",
    "LOG_WRITE_FAILURES",
    "OFFLINE_MODE",
    "OFFLINE_MODE_STATE",
    "PII_DETECTIONS",
    "PROVIDER_FAILURES",
    "REGISTRY",
    "TICKETS",
    "render_metrics",
]
