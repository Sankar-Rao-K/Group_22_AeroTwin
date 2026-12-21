"""Day 5: analytical ramp, refinement, and shared-boundary handoff."""
import json
from pathlib import Path
import runpy
from types import SimpleNamespace

import numpy as np
import pytest
from scipy.integrate import quad
from scipy.special import erfc

from scripts.run_reference_2d import select_partial_config
from src.solver.solver_1d import thermal_diffusivity
from src.solver.validation import ramp_exact, ramp_refinement, production_ramp_error

ROOT = Path(__file__).resolve().parents[1]
GRID = SimpleNamespace(**runpy.run_path(str(ROOT/'tests/fixtures/grid_snapshot.py')))


@pytest.fixture
def config():
    return json.loads((ROOT/'tests/fixtures/baseline_material_config.json').read_text())


def test_exact_initial_and_shape(config):
    x = np.linspace(0, .1, 51)
    result = ramp_exact(config, x[None, :], np.array([0, 1, 10])[:, None])
    assert result.shape == (3, 51)
    assert np.all(result[0] == 300) and np.isfinite(result).all()
    assert result.min() >= 300 and result.max() <= 800 + 1e-10


def test_exact_surface_ramp_and_hold(config):
    t = np.array([0, .25, .5, 1, 2, 10])
    np.testing.assert_allclose(ramp_exact(config, 0, t), 300+500*np.minimum(t, 1))


def test_exact_against_independent_quadrature(config):
    alpha = thermal_diffusivity(config)
    x = .003
    for t in (.4, 1., 2., 10.):
        def response(s):
            return erfc(x/(2*np.sqrt(alpha*(t-s)))) if s < t else 0.
        expected = 300+500*quad(response, 0, min(1., t), epsabs=1e-11)[0]
        assert ramp_exact(config, x, t) == pytest.approx(expected, abs=1e-9)


def test_exact_uses_changed_config(config):
    config['conditions'].update(initial_temperature=350, cold_boundary_temperature=350,
                                hot_boundary_temperature=650, heating_ramp_seconds=2)
    config['material']['thermal_conductivity'] = 10
    np.testing.assert_allclose(ramp_exact(config, 0, [0, 1, 2, 3]), [350, 500, 650, 650])
    assert 350 < ramp_exact(config, .003, 2) < 650


@pytest.mark.parametrize('x,t', [(-.01, 1), (.01, -1), (.01, np.nan)])
def test_exact_rejects_invalid_coordinates(config, x, t):
    with pytest.raises(ValueError):
        ramp_exact(config, x, t)


@pytest.mark.parametrize('material', [(20, 8200, 500), (11.4, 8190, 435)])
def test_refinement_errors_decrease(config, material):
    config['material'].update(zip(('thermal_conductivity', 'density', 'specific_heat_capacity'), material))
    result = ramp_refinement(config, grid_api=GRID)
    rows = result['rows']
    errors = [row['exact_error']['max_error_K'] for row in rows]
    assert np.all(np.diff(errors) < 0)
    assert 1.8 < rows[-1]['exact_order'] < 2.2
    assert errors[-1] < 1.
    for j in range(4):
        assert np.all(np.diff([r['by_time'][j]['exact_error']['max_error_K'] for r in rows]) < 0)
        assert np.all(np.diff([r['by_time'][j]['fine_error']['max_error_K'] for r in rows[:-1]]) < 0)
    assert rows[-1]['fine_error'] is None
    assert 0 < result['right_boundary_mismatch_bound_K'] < 1e-10


def test_refinement_grid_and_time_alignment(config):
    rows = ramp_refinement(config, grid_api=GRID)['rows']
    np.testing.assert_allclose([r['dx_m'] for r in rows], [.004, .002, .001, .0005])
    np.testing.assert_allclose([r['dt_s'] for r in rows], [.2, .05, .0125, .003125])
    np.testing.assert_allclose([r['r'] for r in rows], rows[0]['r'])
    assert all(r['max_snapshot_time_offset_s'] < 1e-12 for r in rows)


def test_production_grid_is_separate(config):
    result = production_ramp_error(config, grid_api=GRID)
    assert result['nx'] == 51 and result['dt_s'] == pytest.approx(.1)
    assert result['r'] == pytest.approx(thermal_diffusivity(config)*.1/.002**2)
    assert 0 < result['exact_error']['max_error_K'] < 3
    assert len(result['by_time']) == 4


def test_shared_partial_config_overrides_proposal(config, tmp_path):
    partial = {'heated_y_min_m': .015, 'heated_y_max_m': .035,
               'unheated_left_boundary': 'insulated'}
    config['boundaries'] = {'plate_partial': partial}
    assert select_partial_config(config, tmp_path/'nonexistent.json') == partial


def test_partial_proposal_fallback(config):
    path = ROOT/'config/partial_heating_proposal.json'
    assert select_partial_config(config, path) == json.loads(path.read_text())
