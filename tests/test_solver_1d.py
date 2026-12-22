import json
import runpy
from types import SimpleNamespace
from pathlib import Path
import numpy as np
import pytest
from src.solver.solver_1d import solve_1d, thermal_diffusivity
from src.solver.validation import analytical_1d
from src.solver.export import export_npz, export_1d, export_profile


GRID = SimpleNamespace(**runpy.run_path(str(Path(__file__).parent / "fixtures/grid_snapshot.py")))


@pytest.fixture
def config():
    return json.loads((Path(__file__).parent/'fixtures/baseline_material_config.json').read_text())


def test_boundaries_and_shape(config):
    x,t,H = solve_1d(config, grid_api=GRID)
    assert H.shape == (101,51)
    assert np.all(H[0]==300)
    np.testing.assert_allclose(H[:,0],300+500*np.minimum(t,1))
    np.testing.assert_allclose(H[:,-1],300)
    assert np.isfinite(H).all() and H.min()>=300-1e-9 and H.max()<=800+1e-9
    assert x[-1]==.1 and t[-1]==10


def test_sine_convergence(config):
    a=analytical_1d(config, grid_api=GRID)['max_error_K']
    b=analytical_1d(config,101,.025,grid_api=GRID)['max_error_K']
    assert a<.01 and 3.5<a/b<4.5


def test_config_change(config):
    config['material']['thermal_conductivity']=10
    config['geometry']['length']=.12
    config['simulation']['duration']=2
    config['conditions']['heating_ramp_seconds']=.5
    x,t,H=solve_1d(config, grid_api=GRID)
    assert thermal_diffusivity(config)==pytest.approx(10/(8200*500))
    assert x[-1]==.12 and t[-1]==2
    np.testing.assert_allclose(H[:,0],300+500*np.minimum(t/.5,1))


def test_export(tmp_path,config):
    x,t,H=solve_1d(config, grid_api=GRID)
    export_npz(tmp_path/'rod.npz',x,t,H)
    with np.load(tmp_path/'rod.npz',allow_pickle=False) as z:
        np.testing.assert_array_equal(z['temperature_K'],H)
        np.testing.assert_array_equal(z['x_m'],x)
        np.testing.assert_array_equal(z['time_s'],t)
    export_1d(tmp_path/'rod.csv',x,t[:2],H[:2])
    rows=(tmp_path/'rod.csv').read_text().splitlines()
    assert rows[0]=='x_m,time_s,temperature_K' and len(rows)==1+2*len(x)
    export_profile(tmp_path/'profile.csv',x,H[-1])
    assert len((tmp_path/'profile.csv').read_text().splitlines())==len(x)+1
