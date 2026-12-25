"""NACA 4-digit symmetric profile (Ritika, 13 Dec 2026).

Half thickness at chord position x (0 <= x <= c), with s = x / c and t the
thickness ratio (0.12 for NACA 0012):

    y_t = 5 t c [0.2969 sqrt(s) - 0.1260 s - 0.3516 s^2 + 0.2843 s^3 - 0.1036 s^4]

The last coefficient is -0.1036 instead of the classic -0.1015 so the trailing
edge closes to a point, which keeps the outline a simple closed polygon.
"""

from __future__ import annotations

import numpy as np

A = (0.2969, -0.1260, -0.3516, 0.2843, -0.1036)


def parse_code(code: str) -> float:
    """'NACA 0012' -> 0.12. Only symmetric 00xx profiles."""
    digits = str(code).upper().replace("NACA", "").strip()
    if len(digits) != 4 or not digits.isdigit():
        raise ValueError(f"expected a 4-digit NACA code, got {code!r}")
    if digits[:2] != "00":
        raise ValueError("only symmetric 00xx profiles are supported")
    return int(digits[2:]) / 100.0


def half_thickness(x, chord: float, t_ratio: float):
    """y_t(x) in metres; 0 at both ends."""
    s = np.clip(np.asarray(x, dtype=float) / chord, 0.0, 1.0)
    return 5.0 * t_ratio * chord * (A[0] * np.sqrt(s) + A[1] * s + A[2] * s**2 + A[3] * s**3 + A[4] * s**4)


def cosine_spacing(n: int) -> np.ndarray:
    """n chord stations from 0 to 1, packed near the leading and trailing edges."""
    beta = np.linspace(0.0, np.pi, n)
    return 0.5 * (1.0 - np.cos(beta))


def naca4_profile(code: str = "0012", chord: float = 1.0, n_points: int = 81) -> np.ndarray:
    """Closed outline, counter-clockwise: trailing edge -> upper side -> leading edge -> lower side.

    Returns (2 * n_points - 2, 2) points without duplicates; the first point is the trailing edge.
    """
    t_ratio = parse_code(code)
    x = cosine_spacing(n_points) * chord
    yt = half_thickness(x, chord, t_ratio)
    upper = np.column_stack((x[::-1], yt[::-1]))
    lower = np.column_stack((x[1:-1], -yt[1:-1]))
    return np.vstack((upper, lower))


def inside_profile(x, y, chord: float, t_ratio: float):
    """True where (x, y) lies inside the section."""
    x = np.asarray(x, dtype=float)
    return (x >= 0) & (x <= chord) & (np.abs(np.asarray(y)) <= half_thickness(x, chord, t_ratio))


def plot_profile(code: str, chord: float, path) -> None:
    """Save a picture of the outline in millimetres (needs matplotlib)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    pts = naca4_profile(code, chord, 81) * 1000
    fig, ax = plt.subplots(figsize=(8, 2.6))
    ax.fill(pts[:, 0], pts[:, 1], color="#cbd5e1", edgecolor="#334155", linewidth=1)
    ax.plot(pts[:, 0], pts[:, 1], ".", color="#334155", markersize=2)
    ax.set_aspect("equal")
    ax.set_xlabel("x along the chord (mm)")
    ax.set_ylabel("y (mm)")
    ax.set_title(f"{code}, chord {chord * 1000:.1f} mm ({len(pts)} outline points)")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    from pathlib import Path

    from ..physics.config import load_blade_spec
    spec = load_blade_spec()
    pts = naca4_profile(spec["profile"], spec["chord"])
    t = parse_code(spec["profile"])
    print(f"{spec['profile']}: chord {spec['chord'] * 1000:.1f} mm, max thickness {t * spec['chord'] * 1000:.2f} mm, "
          f"{len(pts)} outline points, span {spec['span'] * 1000:.1f} mm")
    out = Path(__file__).resolve().parents[2] / "docs" / "blade_profile.png"
    plot_profile(spec["profile"], spec["chord"], out)
    print("saved", out)
