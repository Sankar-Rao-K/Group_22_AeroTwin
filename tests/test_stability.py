import pytest
from src.solver.stability import max_stable_dt, stable_dt

ALPHA = 20 / (8200 * 500)  # historical provisional test fixture, not production config


@pytest.mark.parametrize("spacing,limit", [((.002,), .410), ((.002,.002), .205), ((.002,.002,.002), .410/3)])
def test_limits(spacing, limit):
    assert max_stable_dt(ALPHA, *spacing) == pytest.approx(limit)
    assert stable_dt(.1, ALPHA, *spacing) == .1
    assert stable_dt(10, ALPHA, *spacing) == pytest.approx(.9 * limit)


@pytest.mark.parametrize("args", [(0,.002), (ALPHA,0), (ALPHA,float('nan')), (ALPHA,.002,None,.002)])
def test_invalid_spacing(args):
    with pytest.raises(ValueError):
        max_stable_dt(*args)


def test_invalid_requested():
    with pytest.raises(ValueError):
        stable_dt(0, ALPHA, .002)
