"""Régression multiple NumPy par descente de gradient batch, MSE sans facteur 1/2.

Ce module ne charge aucun dataset et n'ajuste aucun preprocessing. L'appelant
fournit une matrice dont l'ordre des colonnes est déjà fixé, sans intercept.
"""
from __future__ import annotations

import hashlib
import json
from numbers import Integral, Real
from pathlib import Path

import numpy as np


def _real_scalar(value, name: str, minimum: float | None = None, strict: bool = False) -> float:
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, Real):
        raise ValueError(f'{name} doit être un scalaire réel')
    result = float(value)
    if not np.isfinite(result) or (minimum is not None and (result <= minimum if strict else result < minimum)):
        raise ValueError(f'{name} non fini ou hors domaine autorisé')
    return result


def _numeric_array(value, name: str, dimensions: int) -> np.ndarray:
    try:
        values = np.asarray(value)
    except (TypeError, ValueError) as error:
        raise ValueError(f'{name} doit être un tableau numérique régulier') from error
    if values.ndim != dimensions or values.size == 0 or values.dtype.kind not in 'iuf':
        raise ValueError(f'{name} : tableau réel {dimensions}D non vide requis, sans chaîne, booléen ou complexe')
    result = values.astype(np.float64, copy=False)
    if not np.isfinite(result).all():
        raise ValueError(f'{name} contient NaN ou Infinity')
    return result


def _canonical_json(value: dict) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('utf-8')


class LinearRegressionScratch:
    """Prédire X @ w + b et minimiser mean((X @ w + b - y)**2).

    tolerance porte sur la norme euclidienne du gradient augmenté [dw, db].
    L'historique inclut l'état initial à zéro, puis chaque mise à jour acceptée.
    n_iter_ compte ces mises à jour. Une divergence lève FloatingPointError et
    invalide predict/save ; failed_iteration_ identifie la tentative rejetée.
    Les noms de colonnes sont des annotations : leur ordre reste à la charge
    du preprocessing. Chaque fit repart à zéro, sans warm start.
    """

    FORMAT_VERSION = '1.0'

    def __init__(self, learning_rate: float = .01, max_iterations: int = 10000,
                 tolerance: float = 1e-8, divergence_factor: float = 1e12,
                 record_parameter_history: bool = False):
        self.learning_rate = learning_rate
        self.max_iterations = max_iterations
        self.tolerance = tolerance
        self.divergence_factor = divergence_factor
        self.record_parameter_history = record_parameter_history
        self._validate_hyperparameters()
        self._reset()

    def _validate_hyperparameters(self):
        self.learning_rate = _real_scalar(self.learning_rate, 'learning_rate', 0, strict=True)
        self.tolerance = _real_scalar(self.tolerance, 'tolerance', 0)
        self.divergence_factor = _real_scalar(self.divergence_factor, 'divergence_factor', 1, strict=True)
        if isinstance(self.max_iterations, (bool, np.bool_)) or not isinstance(self.max_iterations, Integral) or self.max_iterations <= 0:
            raise ValueError('max_iterations doit être un entier strictement positif')
        if not isinstance(self.record_parameter_history, bool):
            raise ValueError('record_parameter_history doit être booléen')
        self.max_iterations = int(self.max_iterations)

    def _reset(self):
        self._weights = None
        self._bias = None
        self.n_features_in_ = None
        self.feature_names_ = None
        self._loss_history = []
        self._gradient_history = []
        self._parameter_history = []
        self.n_iter_ = 0
        self.converged_ = False
        self.stop_reason_ = 'not_fitted'
        self.failed_iteration_ = None
        self._fitted = False

    @property
    def coef_(self):
        return None if self._weights is None else self._weights.copy()

    @property
    def intercept_(self):
        return self._bias

    @property
    def loss_history_(self):
        return list(self._loss_history)

    @property
    def gradient_norm_history_(self):
        return list(self._gradient_history)

    @property
    def gradient_norm_(self):
        return self._gradient_history[-1] if self._gradient_history else None

    @property
    def parameter_history_(self):
        return np.array(self._parameter_history, dtype=np.float64, copy=True) if self.record_parameter_history else None

    def _require_fit(self):
        if not self._fitted:
            raise ValueError('Modèle non entraîné ou fit échoué ; appeler fit avant predict/save')

    @staticmethod
    def _training_arrays(X, y):
        matrix = _numeric_array(X, 'X', 2)
        target = _numeric_array(y, 'y', 1)
        if matrix.shape[0] != target.shape[0]:
            raise ValueError('X et y doivent avoir le même nombre d’observations ; y doit être de forme (m,)')
        return matrix, target

    def _parameters(self, n_features: int, weights, bias):
        if weights is None and bias is None:
            self._require_fit()
            weights, bias = self._weights, self._bias
        elif weights is None or bias is None:
            raise ValueError('Fournir weights et bias ensemble pour une évaluation explicite')
        vector = _numeric_array(weights, 'weights', 1)
        scalar = _real_scalar(bias, 'bias')
        if len(vector) != n_features:
            raise ValueError('Nombre de features incompatible avec les poids')
        return vector, scalar

    @staticmethod
    def _residuals(matrix, target, weights, bias):
        with np.errstate(over='raise', invalid='raise', divide='raise'):
            residuals = matrix @ weights + bias - target
        if not np.isfinite(residuals).all():
            raise FloatingPointError('Prédictions/résidus non finis')
        return residuals

    @staticmethod
    def _loss(residuals):
        with np.errstate(over='raise', invalid='raise', divide='raise'):
            value = float(np.mean(residuals**2))
        if not np.isfinite(value):
            raise FloatingPointError('MSE non finie')
        return value

    @staticmethod
    def _gradients(matrix, residuals):
        m = len(residuals)
        with np.errstate(over='raise', invalid='raise', divide='raise'):
            dw = (2.0/m) * (matrix.T @ residuals)
            db = float((2.0/m) * residuals.sum())
        if not np.isfinite(dw).all() or not np.isfinite(db):
            raise FloatingPointError('Gradient non fini')
        return dw, db

    @classmethod
    def _statistics(cls, matrix, target, weights, bias):
        residuals = cls._residuals(matrix, target, weights, bias)
        loss = cls._loss(residuals)
        dw, db = cls._gradients(matrix, residuals)
        # hypot évite un overflow artificiel dû au carré d'un gradient fini.
        norm = float(np.hypot.reduce(np.r_[dw, db]))
        if not np.isfinite(norm):
            raise FloatingPointError('Norme du gradient non finie')
        return loss, dw, db, norm

    def compute_loss(self, X, y, *, weights=None, bias=None) -> float:
        """Évaluer l'état ajusté, ou des paramètres explicites même avant fit."""
        matrix, target = self._training_arrays(X, y)
        vector, scalar = self._parameters(matrix.shape[1], weights, bias)
        return self._loss(self._residuals(matrix, target, vector, scalar))

    def compute_gradients(self, X, y, *, weights=None, bias=None):
        """Renvoyer (dw de forme (n,), db scalaire), sans modifier l'état."""
        matrix, target = self._training_arrays(X, y)
        vector, scalar = self._parameters(matrix.shape[1], weights, bias)
        return self._gradients(matrix, self._residuals(matrix, target, vector, scalar))

    def fit(self, X, y, *, feature_names=None):
        self._reset()  # Un nouvel appel invalide aussi l'ancien modèle si la validation échoue.
        self._validate_hyperparameters()
        matrix, target = self._training_arrays(X, y)
        self.n_features_in_ = matrix.shape[1]
        if feature_names is not None:
            try:
                if isinstance(feature_names, (str, bytes)):
                    raise TypeError('Les noms doivent former une séquence')
                names = list(feature_names)
            except TypeError as error:
                raise ValueError('feature_names doit être une séquence de noms') from error
            if (len(names) != self.n_features_in_ or any(not isinstance(n, str) or not n.strip() for n in names)
                    or len(set(names)) != len(names)):
                raise ValueError('feature_names doit contenir n noms uniques non vides')
            self.feature_names_ = names
        self._weights = np.zeros(self.n_features_in_, dtype=np.float64)
        self._bias = 0.0
        try:
            loss, dw, db, norm = self._statistics(matrix, target, self._weights, self._bias)
            self._record(loss, norm)
            if norm <= self.tolerance:
                self.converged_ = True
                self.stop_reason_ = 'gradient_tolerance'
            else:
                initial_scale = max(1.0, loss)
                for step in range(1, self.max_iterations + 1):
                    self.failed_iteration_ = step
                    # Les deux gradients proviennent exactement du même état.
                    with np.errstate(over='raise', invalid='raise', divide='raise'):
                        next_weights = self._weights - self.learning_rate * dw
                        next_bias = self._bias - self.learning_rate * db
                    next_loss, next_dw, next_db, next_norm = self._statistics(matrix, target, next_weights, next_bias)
                    if next_loss / initial_scale > self.divergence_factor:
                        self.stop_reason_ = 'loss_diverged'
                        raise FloatingPointError('Divergence : coût au-delà du facteur de protection')
                    self._weights, self._bias = next_weights, float(next_bias)
                    loss, dw, db, norm = next_loss, next_dw, next_db, next_norm
                    self.n_iter_ = step
                    self.failed_iteration_ = None
                    self._record(loss, norm)
                    if norm <= self.tolerance:
                        self.converged_ = True
                        self.stop_reason_ = 'gradient_tolerance'
                        break
                else:
                    self.stop_reason_ = 'max_iterations'
        except FloatingPointError as error:
            if self.stop_reason_ != 'loss_diverged':
                self.stop_reason_ = 'non_finite_arithmetic'
            self.converged_ = False
            raise FloatingPointError(f'Fit interrompu ({self.stop_reason_}) : {error}') from error
        self._fitted = True
        return self

    def _record(self, loss, norm):
        self._loss_history.append(float(loss))
        self._gradient_history.append(float(norm))
        if self.record_parameter_history:
            self._parameter_history.append(np.r_[self._weights, self._bias].copy())

    def predict(self, X) -> np.ndarray:
        self._require_fit()
        matrix = _numeric_array(X, 'X', 2)
        if matrix.shape[1] != self.n_features_in_:
            raise ValueError('Nombre de features incompatible en prédiction')
        with np.errstate(over='raise', invalid='raise', divide='raise'):
            prediction = matrix @ self._weights + self._bias
        if not np.isfinite(prediction).all():
            raise FloatingPointError('Prédiction non finie')
        return prediction  # Ni clipping ni arrondi, même pour une prédiction négative.

    def get_params(self) -> dict:
        """Renvoyer les hyperparamètres ; coef_/intercept_ exposent les paramètres appris."""
        return {name: getattr(self, name) for name in ['learning_rate', 'max_iterations', 'tolerance',
                'divergence_factor', 'record_parameter_history']}

    def save(self, path) -> None:
        self._require_fit()
        payload = {'hyperparameters': self.get_params(), 'weights': self._weights.tolist(), 'bias': self._bias,
            'n_features': self.n_features_in_, 'feature_names': self.feature_names_,
            'n_iterations': self.n_iter_, 'converged': self.converged_, 'stop_reason': self.stop_reason_,
            'loss_history': self.loss_history_, 'gradient_norm_history': self.gradient_norm_history_,
            'parameter_history': self.parameter_history_.tolist() if self.record_parameter_history else None}
        document = {'format_version': self.FORMAT_VERSION, 'payload': payload,
                    'sha256': hashlib.sha256(_canonical_json(payload)).hexdigest()}
        content = json.dumps(document, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + '\n'
        destination = Path(path)
        if destination.exists():
            if destination.read_text(encoding='utf-8') != content:
                raise ValueError('Sauvegarde existante différente ; choisir un nouveau chemin')
        else:
            with destination.open('x', encoding='utf-8') as target:
                target.write(content)

    @classmethod
    def load(cls, path):
        def invalid(value):
            raise ValueError(f'Constante JSON interdite : {value}')
        def unique(pairs):
            result = {}
            for key, value in pairs:
                if key in result:
                    raise ValueError('Clé JSON dupliquée')
                result[key] = value
            return result
        try:
            document = json.loads(Path(path).read_text(encoding='utf-8'), parse_constant=invalid, object_pairs_hook=unique)
            if document['format_version'] != cls.FORMAT_VERSION:
                raise ValueError('Version de sauvegarde incompatible')
            state = document['payload']
            if hashlib.sha256(_canonical_json(state)).hexdigest() != document['sha256']:
                raise ValueError('Intégrité SHA-256 de la sauvegarde invalide')
            model = cls(**state['hyperparameters'])
            n = state['n_features']
            iterations = state['n_iterations']
            if type(n) is not int or n <= 0 or type(iterations) is not int or not 0 <= iterations <= model.max_iterations:
                raise ValueError('Dimensions ou nombre d’itérations invalides')
            weights = _numeric_array(state['weights'], 'weights', 1)
            bias = _real_scalar(state['bias'], 'bias')
            losses = _numeric_array(state['loss_history'], 'loss_history', 1)
            norms = _numeric_array(state['gradient_norm_history'], 'gradient_norm_history', 1)
            if (len(weights) != n or len(losses) != iterations + 1 or len(norms) != len(losses)
                    or (losses < 0).any() or (norms < 0).any()):
                raise ValueError('Paramètres ou historiques incohérents')
            names = state['feature_names']
            if names is not None and (not isinstance(names, list) or len(names) != n
                    or any(not isinstance(name, str) or not name.strip() for name in names) or len(set(names)) != n):
                raise ValueError('Noms de features invalides')
            if type(state['converged']) is not bool or state['stop_reason'] not in ['gradient_tolerance', 'max_iterations']:
                raise ValueError('Statut de convergence invalide')
            if (state['converged'] != (state['stop_reason'] == 'gradient_tolerance')
                    or state['converged'] != (norms[-1] <= model.tolerance)
                    or (not state['converged'] and iterations != model.max_iterations)):
                raise ValueError('Convergence incompatible avec le gradient ou les itérations')
            history = state['parameter_history']
            if model.record_parameter_history:
                history = _numeric_array(history, 'parameter_history', 2)
                if (history.shape != (iterations+1, n+1) or np.any(history[0] != 0)
                        or not np.array_equal(history[-1], np.r_[weights, bias])):
                    raise ValueError('Historique de paramètres incohérent')
            elif history is not None:
                raise ValueError('Historique de paramètres inattendu')
            model._weights, model._bias = weights.copy(), bias
            model.n_features_in_, model.feature_names_ = n, names
            model.n_iter_, model.converged_, model.stop_reason_ = iterations, state['converged'], state['stop_reason']
            model._loss_history, model._gradient_history = losses.tolist(), norms.tolist()
            model._parameter_history = [row.copy() for row in history] if model.record_parameter_history else []
            model._fitted = True
            return model
        except (KeyError, TypeError, OverflowError) as error:
            raise ValueError('Structure de sauvegarde invalide') from error
