"""Vérifications mathématiques indépendantes sur données exclusivement synthétiques."""
import hashlib
import itertools
import json

import numpy as np
import pytest

from src.linear_regression import LinearRegressionScratch


def synthetic_cases():
    """Problèmes identifiables connus ; aucun fichier ou artefact BikeShare lu."""
    simple = np.linspace(-2, 2, 81).reshape(-1, 1)
    multiple = np.array(list(itertools.product([-1., 1.], repeat=3)))
    return [('simple', simple, 3*simple[:, 0]+5, np.array([3.]), 5.),
            ('multiple', multiple, multiple @ np.array([2., -4., 3.])+7,
             np.array([2., -4., 3.]), 7.)]


def gradient_check_results():
    """Différences finies de l'objectif indépendant ; chaque poids et biais vérifiés."""
    rng = np.random.default_rng(4505)
    results = []
    epsilon = 1e-6
    for m, n, offset in [(5, 3, .7), (7, 2, -1.2), (4, 1, 2.3)]:
        X = rng.normal(size=(m, n))
        y = rng.normal(size=m)
        weights = rng.normal(size=n)
        analytic_w, analytic_b = LinearRegressionScratch().compute_gradients(X, y, weights=weights, bias=offset)
        analytic = np.r_[analytic_w, analytic_b]
        theta = np.r_[weights, offset]
        def independent_cost(parameters):
            return float(np.mean((X @ parameters[:-1] + parameters[-1] - y)**2))
        numerical = np.empty(n+1)
        for index in range(n+1):
            plus, minus = theta.copy(), theta.copy()
            plus[index] += epsilon
            minus[index] -= epsilon
            numerical[index] = (independent_cost(plus) - independent_cost(minus))/(2*epsilon)
        absolute = np.abs(analytic-numerical)
        relative = np.linalg.norm(analytic-numerical) / max(np.linalg.norm(analytic)+np.linalg.norm(numerical), 1e-12)
        results.append({'m': m, 'n': n, 'epsilon': epsilon, 'analytic': analytic.tolist(),
            'numerical': numerical.tolist(), 'absolute_errors': absolute.tolist(),
            'max_absolute_error': float(absolute.max()), 'relative_l2_error': float(relative)})
    return results


def analytical_reference_result():
    """lstsq est exclusivement une référence dans ce module de tests synthétiques."""
    rng = np.random.default_rng(4506)
    X = rng.normal(size=(60, 4))
    expected = np.array([1.5, -2., .7, 3.])
    y = X @ expected + 2.0 + .1*rng.normal(size=60)
    augmented = np.column_stack([X, np.ones(len(X))])
    analytical, _, rank, _ = np.linalg.lstsq(augmented, y, rcond=None)
    model = LinearRegressionScratch(learning_rate=.05, max_iterations=20000, tolerance=1e-10).fit(X, y)
    return model, X, y, analytical, int(rank)


def test_exact_predictions_mse_gradients_and_simultaneous_update():
    X = np.array([[1., 2.], [3., 4.]])
    y = np.array([1., 2.])
    model = LinearRegressionScratch(learning_rate=.1, max_iterations=1, tolerance=0)
    # À zéro : erreurs [-1,-2], MSE=2.5, dw=[-7,-10], db=-3.
    assert model.compute_loss(X, y, weights=[0., 0.], bias=0) == 2.5
    dw, db = model.compute_gradients(X, y, weights=[0., 0.], bias=0)
    np.testing.assert_array_equal(dw, [-7., -10.])
    assert db == -3
    model.fit(X, y)
    np.testing.assert_allclose(model.coef_, [.7, 1.])
    assert model.intercept_ == pytest.approx(.3)
    np.testing.assert_allclose(model.predict(X), [3., 6.4])
    assert model.compute_loss(X, y) == pytest.approx((2**2+4.4**2)/2)
    assert model.loss_history_ == pytest.approx([2.5, model.compute_loss(X, y)])


def test_gradient_check_each_weight_and_bias_multiple_configurations():
    for result in gradient_check_results():
        np.testing.assert_allclose(result['analytic'], result['numerical'], rtol=1e-5, atol=1e-6)
        assert result['max_absolute_error'] < 1e-6
        assert result['relative_l2_error'] < 1e-7


def test_known_simple_and_multiple_regressions():
    # Données centrées, covariances bien conditionnées : 1e-7 est plus large que
    # l'erreur paramétrique induite par la norme de gradient finale <=1e-10.
    for _, X, y, expected_w, expected_b in synthetic_cases():
        model = LinearRegressionScratch(.1, 5000, 1e-10).fit(X, y)
        assert model.converged_ and model.stop_reason_ == 'gradient_tolerance'
        np.testing.assert_allclose(model.coef_, expected_w, atol=1e-7, rtol=0)
        assert model.intercept_ == pytest.approx(expected_b, abs=1e-7)
        np.testing.assert_allclose(model.predict(X), y, atol=1e-7, rtol=0)
        assert model.compute_loss(X, y) < 1e-14


def test_independent_analytical_reference_on_identifiable_noisy_data():
    model, X, y, reference, rank = analytical_reference_result()
    assert rank == X.shape[1]+1 and model.converged_
    np.testing.assert_allclose(np.r_[model.coef_, model.intercept_], reference, atol=1e-7, rtol=0)
    prediction = np.column_stack([X, np.ones(len(X))]) @ reference
    np.testing.assert_allclose(model.predict(X), prediction, atol=1e-7, rtol=0)
    assert model.compute_loss(X, y) == pytest.approx(np.mean((prediction-y)**2), abs=1e-12)


def test_convergence_history_and_stopping_semantics():
    _, X, y, _, _ = synthetic_cases()[0]
    model = LinearRegressionScratch(.1, 5000, 1e-10, record_parameter_history=True).fit(X, y)
    assert len(model.loss_history_) == len(model.gradient_norm_history_) == model.n_iter_+1
    assert model.loss_history_[-1] == model.compute_loss(X, y)
    assert model.gradient_norm_ <= model.tolerance
    assert all(a >= b for a, b in zip(model.loss_history_, model.loss_history_[1:]))
    history = model.parameter_history_
    np.testing.assert_array_equal(history[0], [0., 0.])
    np.testing.assert_array_equal(history[-1], np.r_[model.coef_, model.intercept_])
    zero = LinearRegressionScratch().fit(np.ones((3, 2)), np.zeros(3))
    assert zero.converged_ and zero.n_iter_ == 0 and zero.loss_history_ == [0.]
    tiny = LinearRegressionScratch(1e-30, 3, 1e-12).fit(X, y)
    assert not tiny.converged_ and tiny.n_iter_ == 3 and tiny.stop_reason_ == 'max_iterations'
    assert tiny.gradient_norm_ > 1 and tiny.loss_history_[0] == tiny.loss_history_[-1]


def test_invalid_hyperparameters_and_data_shapes():
    for options in [{'learning_rate': 0}, {'learning_rate': np.inf}, {'learning_rate': True},
                    {'learning_rate': -1}, {'max_iterations': 0}, {'max_iterations': 2.5},
                    {'max_iterations': True}, {'tolerance': -1}, {'tolerance': np.nan},
                    {'divergence_factor': 1}, {'record_parameter_history': 'yes'}]:
        with pytest.raises(ValueError):
            LinearRegressionScratch(**options)
    valid_X, valid_y = np.array([[1., 2.], [3., 4.]]), np.array([1., 2.])
    for X, y in [(valid_X[0], valid_y), (np.empty((0, 2)), np.empty(0)),
                 (np.empty((2, 0)), valid_y), (valid_X, valid_y[:, None]),
                 (valid_X, [1]), (valid_X, [1, np.nan]), (valid_X, [1, np.inf]),
                 (valid_X.astype(str), valid_y), (np.ones((2, 2), dtype=bool), valid_y),
                 (valid_X.astype(complex), valid_y), (np.full((2, 2), np.inf), valid_y)]:
        with pytest.raises(ValueError):
            LinearRegressionScratch().fit(X, y)
    for names in ['ab', 2, ['x', 'x'], ['x']]:
        with pytest.raises(ValueError):
            LinearRegressionScratch().fit(valid_X, valid_y, feature_names=names)


def test_prediction_guards_and_no_clipping():
    with pytest.raises(ValueError, match='non entraîné'):
        LinearRegressionScratch().predict([[1.]])
    _, X, y, _, _ = synthetic_cases()[0]
    model = LinearRegressionScratch(.1, 5000, 1e-10).fit(X, y)
    assert model.predict([[-10.]]).shape == (1,)
    assert model.predict([[-10.]])[0] == pytest.approx(-25., abs=1e-7)
    for wrong in [[[1., 2.]], [1.], [[np.nan]]]:
        with pytest.raises(ValueError):
            model.predict(wrong)


def test_numeric_divergence_is_explicit_and_model_invalidated():
    _, X, y, _, _ = synthetic_cases()[0]
    for rate, reason in [(10., 'loss_diverged'), (1e308, 'non_finite_arithmetic')]:
        model = LinearRegressionScratch(rate, 100, divergence_factor=1e6)
        with pytest.raises(FloatingPointError):
            model.fit(X, y)
        assert model.stop_reason_ == reason and model.converged_ is False
        assert model.failed_iteration_ is not None
        assert np.isfinite(model.loss_history_).all()
        with pytest.raises(ValueError):
            model.predict([[0.]])
    # Entrées finies, mais arithmétique intermédiaire non représentable.
    for X, y in [(np.array([[1e308]]), np.array([2.])),
                 (np.zeros((1, 1)), np.array([1e308]))]:
        model = LinearRegressionScratch()
        with pytest.raises(FloatingPointError):
            model.fit(X, y)
        assert model.stop_reason_ == 'non_finite_arithmetic' and not model.converged_


def test_synthetic_v1_v2_dimensions_and_single_prediction():
    rng = np.random.default_rng(4511)
    for n in [11, 56]:
        X = rng.normal(size=(4*n+20, n))
        weights = np.linspace(-1., 1., n)
        y = X @ weights + 1.25
        model = LinearRegressionScratch(.05, 10000, 1e-9).fit(X, y)
        assert model.n_features_in_ == n and model.converged_
        np.testing.assert_allclose(model.predict(X), y, atol=1e-7, rtol=0)
        assert model.predict(X[:1]).shape == (1,)


def test_input_preservation_reproducibility_and_refit_reset():
    _, X, y, _, _ = synthetic_cases()[0]
    before_X, before_y = X.copy(), y.copy()
    model = LinearRegressionScratch(.1, 5000, 1e-10).fit(X, y)
    original = model.coef_.copy(), model.intercept_, model.loss_history_
    np.testing.assert_array_equal(X, before_X)
    np.testing.assert_array_equal(y, before_y)
    model.fit(X, -y)
    np.testing.assert_allclose(model.coef_, -original[0], atol=1e-12)
    assert model.intercept_ == pytest.approx(-original[1])
    model.fit(X, y)
    np.testing.assert_array_equal(model.coef_, original[0])
    assert model.intercept_ == original[1] and model.loss_history_ == original[2]
    exposed = model.coef_
    exposed[:] = 999
    np.testing.assert_array_equal(model.coef_, original[0])


def test_transparent_serialization_predictions_and_integrity(tmp_path):
    _, X, y, _, _ = synthetic_cases()[1]
    for track in [False, True]:
        model = LinearRegressionScratch(.1, 5000, 1e-10, record_parameter_history=track).fit(X, y, feature_names=['x1', 'x2', 'x3'])
        path = tmp_path / f'synthetic-{track}.json'
        model.save(path)
        loaded = LinearRegressionScratch.load(path)
        np.testing.assert_array_equal(loaded.predict(X), model.predict(X))
        assert loaded.get_params() == model.get_params() and loaded.feature_names_ == model.feature_names_
        assert loaded.loss_history_ == model.loss_history_ and loaded.converged_ == model.converged_
        corrupt = json.loads(path.read_text(encoding='utf-8'))
        corrupt['payload']['weights'][0] += 1
        path.write_text(json.dumps(corrupt), encoding='utf-8')
        with pytest.raises(ValueError, match='Intégrité'):
            LinearRegressionScratch.load(path)
        corrupt['payload']['n_features'] = 99
        canonical = json.dumps(corrupt['payload'], ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('utf-8')
        corrupt['sha256'] = hashlib.sha256(canonical).hexdigest()
        path.write_text(json.dumps(corrupt), encoding='utf-8')
        with pytest.raises(ValueError, match='incohérents'):
            LinearRegressionScratch.load(path)


def test_explicit_parameter_evaluation_does_not_fit_or_mutate():
    X, y = np.array([[1., -1.], [2., .5]]), np.array([2., 3.])
    model = LinearRegressionScratch()
    weights = np.array([.4, -.2])
    before = weights.copy()
    assert np.isfinite(model.compute_loss(X, y, weights=weights, bias=.7))
    dw, db = model.compute_gradients(X, y, weights=weights, bias=.7)
    assert dw.shape == (2,) and isinstance(db, float)
    np.testing.assert_array_equal(weights, before)
    assert model.coef_ is None
    with pytest.raises(ValueError):
        model.compute_loss(X, y, weights=weights)
