"""Resolve configurable bill inputs without coupling the core to Home Assistant."""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Any, Mapping


MAX_ABS_INPUT = 1e15


@dataclass(frozen=True)
class InputSpec:
    """A value can be fixed, read from an HA entity, or calculated by a formula."""

    mode: str = "entity"
    value: float | None = None
    entity_id: str | None = None
    formula: str | None = None

    @classmethod
    def from_mapping(cls, raw: Mapping[str, Any]) -> "InputSpec":
        mode = str(raw.get("mode", "entity"))
        if mode not in {"fixed", "entity", "formula"}:
            raise ValueError(f"Unsupported input mode: {mode}")
        value = raw.get("value")
        if mode == "fixed" and value is None:
            raise ValueError("Fixed input requires a numeric value")
        if mode == "entity" and not raw.get("entity_id"):
            raise ValueError("Entity input requires entity_id")
        if mode == "formula" and not raw.get("formula"):
            raise ValueError("Formula input requires formula")
        numeric_value = float(value) if value is not None else None
        if mode == "fixed" and numeric_value is not None:
            if not math.isfinite(numeric_value) or abs(numeric_value) > MAX_ABS_INPUT:
                raise ValueError("Fixed input must be finite and within the supported numeric range")
        return cls(mode=mode, value=numeric_value,
                   entity_id=raw.get("entity_id"), formula=raw.get("formula"))


def resolve_input(spec: InputSpec, entity_states: Mapping[str, Any], variables: Mapping[str, float] | None = None) -> float:
    """Resolve fixed/entity/formula input. Unavailable or non-numeric entities fail loudly."""
    if spec.mode == "fixed":
        assert spec.value is not None
        return spec.value
    if spec.mode == "entity":
        assert spec.entity_id
        raw = entity_states.get(spec.entity_id)
        if raw is None:
            raise ValueError(f"Entity {spec.entity_id} is missing")
        try:
            value = float(raw)
        except (TypeError, ValueError) as err:
            raise ValueError(f"Entity {spec.entity_id} is not numeric: {raw!r}") from err
        if not math.isfinite(value) or abs(value) > MAX_ABS_INPUT:
            raise ValueError(f"Entity {spec.entity_id} is outside the supported numeric range: {raw!r}")
        return value
    if spec.mode == "formula":
        from .formula import evaluate_formula
        assert spec.formula
        return evaluate_formula(spec.formula, variables or {})
    raise ValueError(f"Unsupported input mode: {spec.mode}")
