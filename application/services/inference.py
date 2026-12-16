"""Inférence indépendante de Streamlit, sans entraînement ni logique mathématique dupliquée."""
from copy import deepcopy
from dataclasses import dataclass
import hashlib
from numbers import Real
from pathlib import Path
import warnings

import numpy as np
import pandas as pd

from scripts.validate_data_dictionary import strict_json_load
from src.linear_regression import LinearRegressionScratch
from src.preprocessing import BikeSharePreprocessor, PreprocessingWarning, SOURCE_FEATURES
from src.training import load_selection, safe_path, sha256, verify_hash

ROOT = Path(__file__).resolve().parents[2]


class ArtifactError(ValueError):
    """Artefact absent, modifié ou incompatible ; ne jamais utiliser un substitut."""


class InputError(ValueError):
    """Entrées refusées par le contrat validé."""


def bundle_fingerprint(root=ROOT):
    """Empreintes réelles, pas seulement dates de modification : invalidation du cache."""
    root = Path(root)
    try:
        selection = strict_json_load(root/'models/trained/selection_manifest.json')
        names = sorted(set(selection['locked_files']) | {'models/trained/model_registry.json',
            'models/trained/selection_manifest.json', 'reports/evaluation_summary.json'})
        values = [(name, sha256(safe_path(root, name))) for name in names]
        return hashlib.sha256(repr(values).encode('utf-8')).hexdigest()
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise ArtifactError('Model artifacts are missing or unreadable. Restore the validated project files.') from error


@dataclass
class PredictionResult:
    prediction_raw: np.ndarray
    prediction_nonnegative: np.ndarray
    display_count: np.ndarray
    warnings: list
    model_name: str
    model_version: str
    source_warnings: list


class ModelService:
    """Recharger le registre verrouillé ; une ou plusieurs lignes dans l'ordre fourni."""

    def __init__(self, root=ROOT):
        self.root = Path(root).resolve()
        try:
            registry = strict_json_load(self.root/'models/trained/model_registry.json')
            verify_hash(self.root, registry['selection_manifest'])
            selection = load_selection(self.root)
            if (registry['principal_model'] != selection['selected_model'] or registry['principal_model'] != 'V2'
                    or registry['application_policy'] != 'non_negative' or selection['application_policy'] != 'non_negative'
                    or registry['models']['V2'] != {**selection['models']['V2'], 'metrics': registry['models']['V2']['metrics']}):
                raise ValueError('Registry and selection disagree')
            for key in ['training_summary', 'evaluation_summary']:
                verify_hash(self.root, registry[key])
            entry = registry['models']['V2']
            self._processor = BikeSharePreprocessor.load(verify_hash(self.root, entry['preprocessor']))
            self._model = LinearRegressionScratch.load(verify_hash(self.root, entry['artifact']))
            if (self._model.feature_names_ != entry['feature_names']
                    or self._processor.get_feature_names() != entry['feature_names']
                    or self._model.n_features_in_ != 56 or self._model.get_params() != entry['hyperparameters']):
                raise ValueError('Model/preprocessor contract mismatch')
            self._registry = registry
            self._state = self._processor.to_dict()
            self.fingerprint = bundle_fingerprint(self.root)
        except (OSError, ValueError, KeyError, TypeError) as error:
            raise ArtifactError('Model files failed integrity or compatibility checks. Restore the validated artifacts; no prediction was made.') from error

    @property
    def metadata(self):
        return {'model_name': 'V2', 'model_version': self._registry['version'],
            'source_features': list(SOURCE_FEATURES), 'feature_names': self._model.feature_names_.copy(),
            'fitted_samples': self._state['fitted_samples'], 'training_ranges': deepcopy(self._state['numeric'])}

    def predict(self, observations):
        try:
            with warnings.catch_warnings(record=True) as captured:
                warnings.simplefilter('always', PreprocessingWarning)
                matrix = self._processor.transform(observations)
            raw = self._model.predict(matrix)
        except (ValueError, TypeError, FloatingPointError) as error:
            raise InputError('Invalid inputs. Provide exactly the seven source fields, integer category codes and finite normalized values between 0 and 1.') from error
        alerts = []
        for feature, categories in self._state['categories'].items():
            for value in observations[feature].unique():
                count = categories['counts'][str(int(value))]
                if count < self._state['rare_threshold']:
                    alerts.append({'kind': 'rare_category', 'feature': feature,
                        'rows': np.flatnonzero(observations[feature].to_numpy() == value).tolist(),
                        'message': f'{feature}={int(value)} has only {count} training observations. This estimate has limited support.'})
        for feature, parameters in self._state['numeric'].items():
            outside = ~observations[feature].between(parameters['minimum'], parameters['maximum'])
            if outside.any():
                alerts.append({'kind': 'outside_training_range', 'feature': feature,
                    'rows': np.flatnonzero(outside.to_numpy()).tolist(),
                    'message': f'{feature} is outside the observed training range [{parameters["minimum"]:g}, {parameters["maximum"]:g}]. Extrapolation may be unreliable.'})
        if np.any(raw < 0):
            alerts.append({'kind': 'clipping', 'feature': None, 'rows': np.flatnonzero(raw < 0).tolist(),
                'message': 'A negative raw estimate was set to zero for the non-negative output. The raw prediction is retained.'})
        nonnegative = np.maximum(0, raw)
        return PredictionResult(raw, nonnegative, np.floor(nonnegative+.5).astype(np.int64), alerts,
            'V2', self._registry['version'], [str(item.message) for item in captured])


def observation_from_form(season, hr, workingday, weathersit, temp, humidity_percent, windspeed):
    """Seule conversion d'unité UI : humidité documentée, pourcentage / 100."""
    if (isinstance(humidity_percent, (bool, np.bool_)) or not isinstance(humidity_percent, Real)
            or not np.isfinite(humidity_percent) or not 0 <= humidity_percent <= 100):
        raise InputError('Humidity must be a finite percentage between 0 and 100.')
    return pd.DataFrame([{'season': season, 'hr': hr, 'workingday': workingday,
        'weathersit': weathersit, 'temp': temp, 'hum': humidity_percent/100., 'windspeed': windspeed}], columns=SOURCE_FEATURES)
