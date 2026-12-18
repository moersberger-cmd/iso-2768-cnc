"""Zero-dependency DIN ISO 2768-1 general tolerances & CNC batch time calculator."""

from __future__ import annotations

from typing import Any

# DIN ISO 2768-1 Table 1: Linear dimensions (nominal range in mm: (min_exclusive, max_inclusive))
# Exception: first band is 0.5 <= nominal <= 3.0
LINEAR_TOLERANCES_MM: list[tuple[float, float, dict[str, float | None]]] = [
    (0.5, 3.0, {"f": 0.05, "m": 0.1, "c": 0.2, "v": None}),
    (3.0, 6.0, {"f": 0.05, "m": 0.1, "c": 0.3, "v": 0.5}),
    (6.0, 30.0, {"f": 0.1, "m": 0.2, "c": 0.5, "v": 1.0}),
    (30.0, 120.0, {"f": 0.15, "m": 0.3, "c": 0.8, "v": 1.5}),
    (120.0, 400.0, {"f": 0.2, "m": 0.5, "c": 1.2, "v": 2.5}),
    (400.0, 1000.0, {"f": 0.3, "m": 0.8, "c": 2.0, "v": 4.0}),
    (1000.0, 2000.0, {"f": 0.5, "m": 1.2, "c": 3.0, "v": 6.0}),
    (2000.0, 4000.0, {"f": None, "m": 2.0, "c": 4.0, "v": 8.0}),
]

# DIN ISO 2768-1 Table 2: External radii and chamfer heights
RADIUS_CHAMFER_TOLERANCES_MM: list[tuple[float, float, dict[str, float]]] = [
    (0.5, 3.0, {"f": 0.2, "m": 0.2, "c": 0.4, "v": 0.4}),
    (3.0, 6.0, {"f": 0.5, "m": 0.5, "c": 1.0, "v": 1.0}),
    (6.0, float("inf"), {"f": 1.0, "m": 1.0, "c": 2.0, "v": 2.0}),
]


def _normalize_class(tol_class: str) -> str:
    cls = tol_class.strip().lower()
    if cls not in ("f", "m", "c", "v"):
        raise ValueError(f"Unsupported ISO 2768-1 class '{tol_class}'. Expected one of: f, m, c, v.")
    return cls


def linear_tolerance(nominal_mm: float, tol_class: str = "m") -> dict[str, Any]:
    """Return symmetric ± tolerance in mm for a linear dimension according to DIN ISO 2768-1."""
    cls = _normalize_class(tol_class)
    if nominal_mm < 0.5 or nominal_mm > 4000.0:
        raise ValueError("Nominal linear dimension must be between 0.5 mm and 4000 mm.")
    for idx, (lo, hi, table) in enumerate(LINEAR_TOLERANCES_MM):
        in_band = (lo <= nominal_mm <= hi) if idx == 0 else (lo < nominal_mm <= hi)
        if in_band:
            tol = table[cls]
            return {
                "nominal_mm": nominal_mm,
                "class": cls,
                "tolerance_mm": tol,
                "min_mm": round(nominal_mm - tol, 4) if tol is not None else None,
                "max_mm": round(nominal_mm + tol, 4) if tol is not None else None,
                "norm": "DIN ISO 2768-1",
            }
    raise ValueError("Nominal dimension out of range.")


def radius_tolerance(nominal_mm: float, tol_class: str = "m") -> dict[str, Any]:
    """Return symmetric ± tolerance in mm for external radii and chamfer heights (DIN ISO 2768-1)."""
    cls = _normalize_class(tol_class)
    if nominal_mm < 0.5:
        raise ValueError("Nominal radius/chamfer dimension must be >= 0.5 mm.")
    for idx, (lo, hi, table) in enumerate(RADIUS_CHAMFER_TOLERANCES_MM):
        in_band = (lo <= nominal_mm <= hi) if idx == 0 else (lo < nominal_mm <= hi)
        if in_band:
            tol = table[cls]
            return {
                "nominal_mm": nominal_mm,
                "class": cls,
                "tolerance_mm": tol,
                "min_mm": round(nominal_mm - tol, 4),
                "max_mm": round(nominal_mm + tol, 4),
                "norm": "DIN ISO 2768-1",
            }
    raise ValueError("Nominal radius/chamfer out of range.")


def check_measurement(nominal_mm: float, measured_mm: float, tol_class: str = "m") -> dict[str, Any]:
    """Check whether a measured linear dimension is within DIN ISO 2768-1 limits."""
    spec = linear_tolerance(nominal_mm, tol_class)
    tol = spec["tolerance_mm"]
    if tol is None:
        return {**spec, "measured_mm": measured_mm, "deviation_mm": round(measured_mm - nominal_mm, 4), "ok": None}
    dev = round(measured_mm - nominal_mm, 6)
    return {
        **spec,
        "measured_mm": measured_mm,
        "deviation_mm": round(dev, 4),
        "ok": abs(dev) <= tol + 1e-9,
    }


def estimate_cnc_job_hours(
    setup_minutes: float,
    cycle_minutes: float,
    quantity: int,
    efficiency: float = 0.85,
) -> dict[str, float]:
    """Estimate total CNC machine hours for a production batch (setup + quantity * cycle / efficiency)."""
    if setup_minutes < 0 or cycle_minutes < 0 or quantity <= 0:
        raise ValueError("setup_minutes/cycle_minutes must be >= 0 and quantity > 0.")
    if not (0.1 <= efficiency <= 1.0):
        raise ValueError("efficiency must be between 0.1 and 1.0.")
    raw_minutes = setup_minutes + (cycle_minutes * quantity)
    planned_minutes = raw_minutes / efficiency
    return {
        "raw_hours": round(raw_minutes / 60.0, 2),
        "planned_hours": round(planned_minutes / 60.0, 2),
        "setup_hours": round(setup_minutes / 60.0, 2),
        "run_hours": round((cycle_minutes * quantity) / 60.0, 2),
    }
