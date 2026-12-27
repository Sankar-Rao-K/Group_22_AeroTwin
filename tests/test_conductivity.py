"""SMC-045 conductivity table (Ritika, 23 Dec 2026)."""
import numpy as np
import pytest

from src.physics.config import load_config
from src.physics.conductivity import BTU_IN_PER_FT2_H_F, conductivity, kelvin_to_fahrenheit, load_table, range_summary
from scripts.conductivity_range import penetration_mm, rod_bracket


def test_conversion_matches_our_config_value():
    assert 79 * BTU_IN_PER_FT2_H_F == pytest.approx(11.394, abs=1e-3)          # column 2 at 70 F
    assert load_config()["material"]["thermal_conductivity"] == pytest.approx(79 * BTU_IN_PER_FT2_H_F, abs=0.01)


def test_table_rows_and_units():
    T, k = load_table(2)
    assert T[0] == pytest.approx(294.261, abs=1e-3) and T[-1] == pytest.approx(1366.483, abs=1e-3)   # 70 F and 2000 F
    assert np.all(np.diff(k) > 0)                                                                   # rises with temperature
    assert kelvin_to_fahrenheit(300.0) == pytest.approx(80.33, abs=0.01)


def test_interpolation_hits_table_points_and_refuses_outside():
    T, k = load_table(2)
    assert conductivity(T[3]) == pytest.approx(k[3])
    assert conductivity((T[3] + T[4]) / 2) == pytest.approx((k[3] + k[4]) / 2)
    with pytest.raises(ValueError):
        conductivity(250.0)
    with pytest.raises(ValueError):
        load_table(3)


def test_range_summary_over_our_run():
    s = range_summary(load_config())
    assert 11.3 < s["k_low_W_mK"] < 11.6 and 19.2 < s["k_high_W_mK"] < 19.7
    assert s["k_ratio"] == pytest.approx(s["k_high_W_mK"] / s["k_low_W_mK"])
    assert s["depth_ratio_sqrt"] == pytest.approx(s["k_ratio"] ** 0.5)


def test_penetration_helper():
    x = np.linspace(0, 0.01, 11)
    assert penetration_mm(x, np.array([800, 500, 320, 301.5, 300.5] + [300] * 6)) == pytest.approx(3.0)
    assert penetration_mm(x, np.full(11, 300.0)) == 0.0


def test_higher_conductivity_heats_deeper():
    rb = rod_bracket(load_config(), 19.44)
    assert rb["k_800K"]["warmed_by_1K_reaches_mm"] > rb["k_21C"]["warmed_by_1K_reaches_mm"]
    assert rb["k_800K"]["T_at_10s_K"]["4 mm"] > rb["k_21C"]["T_at_10s_K"]["4 mm"]
