"""Explicit FTCS stability in SI units, for one to three spatial dimensions."""
import math


def max_stable_dt(alpha, dx, dy=None, dz=None):
    """Return 1/(2 alpha sum(1/h**2)) in seconds."""
    if dz is not None and dy is None:
        raise ValueError("dz requires dy")
    spacing = [h for h in (dx, dy, dz) if h is not None]
    if dx is None or not all(math.isfinite(v) and v > 0 for v in [alpha, *spacing]):
        raise ValueError("Positive finite diffusivity and grid spacing required")
    return 1 / (2 * alpha * sum(1 / h**2 for h in spacing))


def stable_dt(requested, alpha, dx, dy=None, dz=None, *, safety=0.9):
    """Keep the requested step unless it exceeds the safety-adjusted limit."""
    if not math.isfinite(requested) or requested <= 0 or not 0 < safety <= 1:
        raise ValueError("Invalid requested time step or safety factor")
    return min(requested, safety * max_stable_dt(alpha, dx, dy, dz))
