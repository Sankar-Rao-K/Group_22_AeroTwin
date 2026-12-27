import numpy as np
import pytest

from src.pinn.baseline import Reference1D, error_metrics, load_reference, make_split, split_indices


def _reference():
    x = np.linspace(0.0, 0.1, 5)
    time = np.linspace(0.0, 10.0, 6)
    temperature = np.full((len(time), len(x)), 300.0)
    temperature[:, 0] = 300.0 + 50.0 * time
    temperature = np.clip(temperature, 300.0, 800.0)
    return Reference1D(x, time, temperature)


def test_load_reference_uses_documented_keys_and_shape(tmp_path):
    data = _reference()
    path = tmp_path / "reference_1d.npz"
    np.savez(path, x_m=data.x_m, time_s=data.time_s, temperature_K=data.temperature_K)
    loaded = load_reference(path)
    assert loaded.temperature_K.shape == (6, 5)


def test_load_reference_rejects_wrong_temperature_shape(tmp_path):
    path = tmp_path / "bad.npz"
    np.savez(path, x_m=np.arange(4), time_s=np.arange(3), temperature_K=np.zeros((4, 3)))
    with pytest.raises(ValueError, match="shape"):
        load_reference(path)


def test_load_reference_rejects_non_monotone_axis(tmp_path):
    path = tmp_path / "bad.npz"
    np.savez(path, x_m=[0.0, 0.2, 0.1], time_s=[0.0, 1.0], temperature_K=np.full((2, 3), 300.0))
    with pytest.raises(ValueError, match="strictly increasing"):
        load_reference(path)


def test_split_indices_are_repeatable_disjoint_and_complete():
    train, test = split_indices(101, seed=17)
    train_again, test_again = split_indices(101, seed=17)
    assert np.array_equal(train, train_again)
    assert np.array_equal(test, test_again)
    assert not set(train) & set(test)
    assert sorted(np.r_[train, test]) == list(range(101))
    assert len(train) == 81


def test_time_split_uses_only_selected_time_levels():
    data = _reference()
    train_x, train_y, test_x, test_y = make_split(data, "time", seed=4)
    assert train_x.shape == (5 * 5, 2)
    assert test_x.shape == (1 * 5, 2)
    assert train_y.shape == (25,) and test_y.shape == (5,)
    assert not set(train_x[:, 1]) & set(test_x[:, 1])


def test_spatial_split_holds_out_x_positions_across_all_times():
    data = _reference()
    train_x, train_y, test_x, test_y = make_split(data, "x", seed=4)
    assert train_x.shape == (6 * 4, 2)
    assert test_x.shape == (6 * 1, 2)
    assert not set(train_x[:, 0]) & set(test_x[:, 0])


def test_error_metrics_are_reported_in_kelvin():
    metrics = error_metrics([302.0, 296.0], [300.0, 300.0])
    assert metrics["rmse_K"] == pytest.approx(np.sqrt(10.0))
    assert metrics["max_abs_error_K"] == pytest.approx(4.0)


def test_error_metrics_reject_empty_or_mismatched_arrays():
    with pytest.raises(ValueError, match="equal shape"):
        error_metrics([1.0], [1.0, 2.0])
    with pytest.raises(ValueError, match="equal shape"):
        error_metrics([], [])
