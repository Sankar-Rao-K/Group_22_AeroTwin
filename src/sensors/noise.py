from __future__ import annotations

import numpy as np


def add_gaussian_noise(
    temperatures: np.ndarray,
    noise_level: float = 0.0,
    seed: int = 2026,
) -> np.ndarray:
    """Add zero-mean Gaussian noise scaled by noise_level * span of temperatures.

    noise_level=0.01 corresponds to 1% of the temperature span (max - min).
    """
    if noise_level < 0.0:
        raise ValueError("noise_level must be >= 0")

    arr = np.asarray(temperatures, dtype=float)
    if noise_level == 0.0:
        return arr.copy()

    span = float(np.max(arr) - np.min(arr))
    scale = span if span > 0.0 else float(np.abs(np.mean(arr)) or 1.0)
    sigma = noise_level * scale

    rng = np.random.default_rng(seed)
    return arr + rng.normal(loc=0.0, scale=sigma, size=arr.shape)


def generate_mock_observations(
    coords: np.ndarray,
    clean_temperatures: np.ndarray,
    noise_level: float = 0.01,
    seed: int = 2026,
) -> dict[str, np.ndarray | float | int]:
    """Bundle sensor coordinates with clean and noisy temperature observations."""
    pts = np.asarray(coords, dtype=float)
    clean = np.asarray(clean_temperatures, dtype=float)
    if pts.shape[0] != clean.shape[0]:
        raise ValueError("coords and clean_temperatures must have the same length")

    noisy = add_gaussian_noise(clean, noise_level=noise_level, seed=seed)
    return {
        "coords": pts,
        "clean_temperature": clean,
        "observed_temperature": noisy,
        "noise_level": float(noise_level),
        "seed": int(seed),
    }
