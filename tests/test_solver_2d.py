import json
import runpy
from types import SimpleNamespace
from pathlib import Path
import numpy as np
import pytest
from src.solver.solver_1d import solve_1d
from src.solver.solver_2d import solve_2d, heated_mask, step_2d
from src.solver.validation import analytical_2d
from src.solver.export import export_npz, export_2d, export_2d_sample

ROOT=Path(__file__).resolve().parents[1]
GRID=SimpleNamespace(**runpy.run_path(str(ROOT/'tests/fixtures/grid_snapshot.py')))

@pytest.fixture
def config():
    return json.loads((ROOT/'tests/fixtures/baseline_material_config.json').read_text())

@pytest.fixture
def partial():
    return json.loads((ROOT/'config/partial_heating_proposal.json').read_text())


def test_default(config):
    x,y,t,H=solve_2d(config,grid_api=GRID)
    assert H.shape==(101,26,51)
    assert np.ptp(H,axis=1).max()==0.0
    assert np.isfinite(H).all() and H.min()>=300-1e-9 and H.max()<=800+1e-9
    assert np.all(H[0]==300) and np.all(H[:,:,-1]==300)
    np.testing.assert_allclose(H[:,:,0],np.broadcast_to((300+500*np.minimum(t,1))[:,None],(len(t),len(y))))
    _,t1,H1=solve_1d(config,grid_api=GRID)
    np.testing.assert_array_equal(t,t1)
    np.testing.assert_allclose(H[:,0,:],H1,atol=1e-10,rtol=0)


def test_partial(config,partial):
    x,y,t,H=solve_2d(config,partial=partial,grid_api=GRID)
    mask=heated_mask(y,partial)
    assert H.shape==(101,26,51) and mask.sum()==10
    assert np.isfinite(H).all() and H.min()>=300-1e-9 and H.max()<=800+1e-9
    assert np.all(H[0]==300) and np.all(H[:,:,-1]==300)
    np.testing.assert_allclose(H[:,mask,0],np.broadcast_to((300+500*np.minimum(t,1))[:,None],(len(t),mask.sum())))
    assert np.ptp(H[-1,:,1]).max()>1
    assert H[-1,0,0]<H[-1,len(y)//2,0]
    np.testing.assert_allclose(H,H[:,::-1,:],atol=1e-10,rtol=0)


def test_reflected_ghost_update():
    old=np.array([[1.,2.,3.],[4.,5.,6.],[7.,8.,9.]])
    new=step_2d(old,.1,.2,100.,20.,np.array([False,True,False]))
    assert new[0,0]==pytest.approx(1+2*.1*(2-1)+2*.2*(4-1))
    assert new[0,1]==pytest.approx(2+.1*(3-2+1-2)+2*.2*(5-2))
    assert new[1,0]==100 and np.all(new[:,-1]==20)


def test_analytical_2d(config):
    assert analytical_2d(config,grid_api=GRID)['max_error_K']<.01


def test_stability_and_config_change(config):
    config['geometry']['length']=.12
    config['simulation']['duration']=2
    config['material']['thermal_conductivity']=40
    x,y,t,H=solve_2d(config,requested_dt=2,grid_api=GRID)
    alpha=40/(8200*500)
    assert x[-1]==.12 and t[-1]==2
    assert alpha*(t[1]-t[0])*(1/(x[1]-x[0])**2+1/(y[1]-y[0])**2)<=.45+1e-12
    assert np.isfinite(H).all()


@pytest.mark.parametrize('lo,hi',[(0,.035),(.035,.015),(.015,.06),(.0151,.0152)])
def test_invalid_partial(config,partial,lo,hi):
    partial.update(heated_y_min_m=lo,heated_y_max_m=hi)
    with pytest.raises(ValueError):
        solve_2d(config,partial=partial,grid_api=GRID)


def test_export(tmp_path,config,partial):
    x,y,t,H=solve_2d(config,partial=partial,grid_api=GRID)
    export_npz(tmp_path/'plate.npz',x,t,H,y=y)
    with np.load(tmp_path/'plate.npz',allow_pickle=False) as z:
        np.testing.assert_array_equal(z['temperature_K'],H)
        np.testing.assert_array_equal(z['y_m'],y)
    export_2d(tmp_path/'plate.csv',x,y,t[:2],H[:2])
    rows=(tmp_path/'plate.csv').read_text().splitlines()
    assert rows[0]=='x_m,y_m,time_s,temperature_K'
    n,j,i=1,2,7
    np.testing.assert_allclose(list(map(float,rows[1+(n*len(y)+j)*len(x)+i].split(','))),[x[i],y[j],t[n],H[n,j,i]])
    export_2d_sample(tmp_path/'sample.csv',x,y,t,H)
    assert (tmp_path/'sample.csv').stat().st_size<1_000_000
