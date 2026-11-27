"""Confidence calibration (Requirement 3.4).

``apply_calibration(raw)`` maps a raw classifier confidence to a calibrated one using the
isotonic (piecewise-constant, monotone) map stored under ``calibration`` in
``config/routing_config.json``. The map is derived by ``evaluation/calibrate.py`` from
``data/development_tickets.json`` only. With no stored map the raw value is returned.
"""
from __future__ import annotations

import bisect
import math
from typing import Any


def _load_params() -> dict[str, Any] | None:
    from src import config

    cal = (config.ROUTING_CONFIG or {}).get("calibration")
    if isinstance(cal, dict) and cal.get("thresholds") and cal.get("values"):
        return cal
    return None


def apply_calibration_params(raw: float, params: dict[str, Any] | None) -> float:
    """Piecewise-constant lookup: ``values[i]`` applies from ``thresholds[i]`` upward."""
    if isinstance(raw, bool) or not isinstance(raw, (int, float)) or not math.isfinite(raw):
        return raw
    raw = min(1.0, max(0.0, float(raw)))
    if not params:
        return raw
    xs, ys = params["thresholds"], params["values"]
    idx = bisect.bisect_right(xs, raw) - 1
    return float(ys[max(idx, 0)])


def apply_calibration(raw: float) -> float:
    """Return the calibrated confidence for ``raw`` (identity when no map is configured).

    Invalid inputs (None, NaN, non-numeric) are returned unchanged so the router can
    escalate them as "confidence missing".
    """
    return apply_calibration_params(raw, _load_params())
