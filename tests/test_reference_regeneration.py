"""Day 7 production-path regeneration, provenance and file-contract checks."""
import json
from pathlib import Path
import shutil

import numpy as np
import pytest

from scripts.regenerate_reference import regenerate, verify
from src.physics.config import load_config, ConfigError

ROOT=Path(__file__).resolve().parents[1]
CONFIG=ROOT/'config/material_config.json'


@pytest.fixture(scope='module')
def generated(tmp_path_factory):
    output=tmp_path_factory.mktemp('day7')
    meta=regenerate(CONFIG,output)
    return output,meta


def test_canonical_reference_fields(generated):
    output,meta=generated
    assert meta['config']==load_config(CONFIG)
    assert meta['fixture_mode'] is False
    assert meta['alpha_m2_s']==pytest.approx(11.4/(8190*435))
    checked=verify(output,CONFIG)
    assert checked['cases']['reference_1d']['shape']==[101,51]
    assert checked['cases']['reference_2d_default']['shape']==[101,26,51]
    assert checked['cases']['reference_2d_partial']['shape']==[101,26,51]
    assert checked['cases']['reference_1d']['csv_rows']==561
    assert checked['cases']['reference_2d_partial']['csv_rows']==3978
    assert checked['uniform_plate_rod_max_difference_K']<1e-8
    assert checked['cases']['reference_2d_partial']['max_interior_y_spread_K']>0
    assert (output/'profile_10s.csv').read_bytes()==(output/'profile_final.csv').read_bytes()


def test_shared_ramp_and_manufactured_validation(generated):
    _,meta=generated
    v=meta['validation']
    assert v['1d']['max_error_K']<.01 and v['2d']['max_error_K']<.01
    assert 3.5 < v['1d']['max_error_K']/v['1d_refined']['max_error_K'] < 4.5
    levels=v['ramp_refinement']['levels']
    assert np.all(np.diff([r['max_exact_error_K'] for r in levels])<0)
    assert 1.8 < levels[-1]['exact_order'] < 2.2
    assert levels[-1]['max_exact_error_K']<1.
    assert 6 < v['ramp_production']['exact_error']['max_error_K'] < 7
    assert v['ramp_production']['right_boundary_mismatch_bound_K'] < 1e-10


def test_csv_tampering_is_detected(generated,tmp_path):
    output,_=generated
    shutil.copytree(output,tmp_path/'bad')
    csv=tmp_path/'bad/reference_1d_sample.csv'
    lines=csv.read_text().splitlines()
    lines[1]=lines[1].rsplit(',',1)[0]+',400'
    csv.write_text('\n'.join(lines)+'\n')
    with pytest.raises(ValueError,match='differs from the full field'):
        verify(tmp_path/'bad',CONFIG)


def test_metadata_provenance_tampering_is_detected(generated,tmp_path):
    output,_=generated
    shutil.copytree(output,tmp_path/'bad')
    path=tmp_path/'bad/metadata.json'
    meta=json.loads(path.read_text())
    meta['provenance']['grid_sha256']='0'*64
    path.write_text(json.dumps(meta))
    with pytest.raises(ValueError,match='Grid hash mismatch'):
        verify(tmp_path/'bad',CONFIG)


def test_historical_fixture_is_not_allowed(tmp_path):
    with pytest.raises((ValueError,ConfigError)):
        regenerate(ROOT/'tests/fixtures/baseline_material_config.json',tmp_path/'out')
    assert not (tmp_path/'out/metadata.json').exists()


def test_changed_material_geometry_and_duration(tmp_path):
    config=load_config(CONFIG)
    config['material']['thermal_conductivity']=9.0
    config['geometry']['length']=.12
    config['simulation']['duration']=.6
    path=tmp_path/'changed.json'
    path.write_text(json.dumps(config))
    output=tmp_path/'out'
    meta=regenerate(path,output,nx=21,ny=11,dt=.07)
    assert meta['config']==config and meta['alpha_m2_s']==pytest.approx(9/(8190*435))
    checks=verify(output,path)
    assert checks['cases']['reference_1d']['shape']==[10,21]
    assert checks['profile_time_s']==.6
    assert (output/'profile_final.csv').exists() and not (output/'profile_10s.csv').exists()
    with np.load(output/'reference_1d.npz',allow_pickle=False) as arr:
        assert arr['x_m'][-1]==.12 and arr['time_s'][-1]==.6


def test_refuse_stale_10s_profile(tmp_path):
    config=load_config(CONFIG)
    config['simulation']['duration']=2
    path=tmp_path/'changed.json'
    path.write_text(json.dumps(config))
    out=tmp_path/'out'
    out.mkdir()
    legacy=out/'profile_10s.csv'
    legacy.write_text('existing file\n')
    with pytest.raises(ValueError,match='new output directory'):
        regenerate(path,out)
    assert legacy.read_text()=='existing file\n'
