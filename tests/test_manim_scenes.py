"""Calculs, sources des courbes et propriétés des véritables vidéos définitives."""
import importlib.util
from pathlib import Path
import sys

import av
import numpy as np
import pytest

from src.linear_regression import LinearRegressionScratch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('bikeshare_animation_common', ROOT/'manim/common.py')
common = importlib.util.module_from_spec(spec)
spec.loader.exec_module(common)


def test_synthetic_line_and_mse_values_match_displayed_observations():
    model = LinearRegressionScratch()
    for weight, bias, expected in [(*common.INITIAL_LINE, 17/12), (*common.FINAL_LINE, 11/16)]:
        direct = np.mean((weight*common.SYNTHETIC_X+bias-common.SYNTHETIC_Y)**2)
        assert direct == pytest.approx(expected)
        assert common.example_mse(weight, bias) == direct
        assert model.compute_loss(common.SYNTHETIC_X[:, None], common.SYNTHETIC_Y,
                                  weights=[weight], bias=bias) == direct
    assert .9*0+1 == 1 and (.9*3+1-(.9*1+1))/(3-1) == pytest.approx(.9)


def test_error_squares_and_gradients_use_factor_two():
    matrix = common.SYNTHETIC_X[:, None]
    errors = matrix[:, 0]*.5+.5-common.SYNTHETIC_Y
    np.testing.assert_array_equal(errors, [0., -2., -.5])
    np.testing.assert_array_equal(errors**2, [0., 4., .25])
    dw, db = LinearRegressionScratch().compute_gradients(matrix, common.SYNTHETIC_Y, weights=[.5], bias=.5)
    np.testing.assert_allclose(dw, [2*np.mean(errors*matrix[:, 0])])
    assert db == pytest.approx(2*np.mean(errors))


@pytest.mark.parametrize('rate,steps', [(.25, 7), (1.1, 2)])
def test_quadratic_trajectory_exact_updates_and_cost(rate, steps):
    positions = common.quadratic_descent(learning_rate=rate, steps=steps)
    expected = 2*(1-2*rate)**np.arange(steps+1)
    np.testing.assert_allclose(positions, expected, atol=1e-14)
    for theta in positions:
        model = LinearRegressionScratch()
        assert model.compute_loss(np.ones((3, 1)), np.zeros(3), weights=[theta], bias=0.) == pytest.approx(theta**2)
        dw, _ = model.compute_gradients(np.ones((3, 1)), np.zeros(3), weights=[theta], bias=0.)
        assert dw[0] == pytest.approx(2*theta)
    assert np.all(np.diff(positions**2) < 0) if rate == .25 else np.all(np.diff(positions**2) > 0)


@pytest.mark.parametrize('name,iterations,features', [('V1', 15486, 11), ('V2', 17573, 56)])
def test_real_convergence_points_are_exact_saved_samples(name, iterations, features):
    entry = common.load_convergence_data()['variants'][name]
    assert entry['iterations'] == iterations and entry['features'] == features
    indices, history = entry['indices'], entry['history']
    assert len(history) == iterations+1
    assert indices[0] == 0 and indices[-1] == iterations
    assert np.all(np.diff(indices) > 0) and len(indices) <= 450
    saved = LinearRegressionScratch.load(ROOT/'models/trained'/f'{name.lower()}.json')
    np.testing.assert_array_equal(history[indices], np.array(saved.loss_history_)[indices])
    assert np.isfinite(history).all() and np.all(history >= 0)
    assert entry['validation_mae'] > 0


@pytest.mark.parametrize('length,limit', [(2, 2), (7, 5), (100, 20)])
def test_history_subsampling_boundaries_and_limits(length, limit):
    indices = common.history_indices(length, limit)
    assert indices[0] == 0 and indices[-1] == length-1 and len(indices) <= limit
    assert np.all(np.diff(indices) > 0)


@pytest.mark.parametrize('name,duration', [('01_linear_regression', 20), ('02_mean_squared_error', 25),
    ('03_gradient_descent', 35), ('04_model_convergence', 30)])
def test_final_video_exists_h264_1080p30_and_complete_decode(name, duration):
    path = ROOT/'video/animations'/(name+'.mp4')
    assert path.is_file() and path.stat().st_size > 10000
    with av.open(str(path)) as container:
        assert len(container.streams.video) == 1 and len(container.streams.audio) == 0
        stream = container.streams.video[0]
        assert (stream.width, stream.height) == (1920, 1080)
        assert stream.codec_context.name == 'h264'
        assert stream.average_rate == 30
        assert float(stream.duration*stream.time_base) == pytest.approx(duration, abs=.02)
        times = [float(frame.time) for frame in container.decode(stream)]
        assert len(times) == duration*30 and len(times) == stream.frames
        assert all(later > earlier for earlier, later in zip(times, times[1:]))
