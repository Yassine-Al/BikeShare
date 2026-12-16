"""Assemblage des hypothèses et résumés, sans preprocessing ni modèle supplémentaire."""
from dataclasses import dataclass
import hashlib

import numpy as np
import pandas as pd

from application.services.inference import InputError, PredictionResult
from src.preprocessing import SOURCE_FEATURES

# Hypothèses illustratives modifiables, sans récupération de météo réelle.
PRESETS = {
    'Rainy working-day morning': dict(season=2, hr=8, workingday=1, weathersit=3, temp=.5, hum=.8, windspeed=.25),
    'Sunny non-working-day morning': dict(season=2, hr=8, workingday=0, weathersit=1, temp=.5, hum=.5, windspeed=.15),
    'Morning rush hour': dict(season=2, hr=8, workingday=1, weathersit=1, temp=.5, hum=.6, windspeed=.15),
    'Evening rush hour': dict(season=2, hr=17, workingday=1, weathersit=1, temp=.5, hum=.6, windspeed=.15),
    'Clear weather': dict(season=2, hr=12, workingday=1, weathersit=1, temp=.6, hum=.5, windspeed=.15),
    'Adverse weather': dict(season=2, hr=12, workingday=1, weathersit=4, temp=.6, hum=.85, windspeed=.35),
}
WEATHER_FIELDS = ['weathersit', 'temp', 'hum', 'windspeed']


def input_signature(observations, model_fingerprint, context=''):
    """Lier un résultat aux valeurs actuelles, y compris ordre, types et artefacts."""
    digest = hashlib.sha256(pd.util.hash_pandas_object(observations, index=True).to_numpy().tobytes()).hexdigest()
    return (model_fingerprint, context, tuple(observations.columns), tuple(map(str, observations.dtypes)), digest)


def output_table(observations, prediction):
    table = observations.reset_index(drop=True).copy()
    table['prediction_raw'] = prediction.prediction_raw
    table['prediction_nonnegative'] = prediction.prediction_nonnegative
    table['display_count'] = prediction.display_count
    return table


def export_csv(table):
    return table.to_csv(index=False).encode('utf-8')


@dataclass
class Comparison:
    table: pd.DataFrame
    prediction: PredictionResult
    difference: float
    absolute_difference: float
    relative_percent: float | None


def compare_scenarios(service, scenario_a, scenario_b):
    if len(scenario_a) != 1 or len(scenario_b) != 1:
        raise InputError('Provide exactly one observation for each scenario.')
    observations = pd.concat([scenario_a, scenario_b], ignore_index=True)
    prediction = service.predict(observations)
    first, second = prediction.prediction_nonnegative
    difference = float(second-first)
    table = output_table(observations, prediction)
    table.insert(0, 'scenario', ['A', 'B'])
    return Comparison(table, prediction, difference, abs(difference),
                      None if first == 0 else float(difference/first*100))


def hourly_observations(conditions, weather=None):
    """Créer 24 lignes ordonnées ; le service valide ensuite tous les domaines."""
    if set(conditions) != set(SOURCE_FEATURES):
        raise InputError('Provide exactly the seven source fields for the daily assumptions.')
    observations = pd.DataFrame([conditions.copy() for _ in range(24)], columns=SOURCE_FEATURES)
    observations['hr'] = np.arange(24, dtype=int)
    if weather is not None:
        if (not isinstance(weather, pd.DataFrame) or len(weather) != 24
                or list(weather.columns) != ['hr']+WEATHER_FIELDS
                or not pd.api.types.is_integer_dtype(weather['hr'])
                or weather['hr'].tolist() != list(range(24))):
            raise InputError('Advanced mode requires exactly 24 ordered rows, with hr = 0 through 23 and the four weather fields.')
        for field in WEATHER_FIELDS:
            observations[field] = weather[field].to_numpy(copy=True)
    return observations


@dataclass
class Forecast:
    table: pd.DataFrame
    prediction: PredictionResult
    total: float
    mean: float
    peak_hour: int
    peak: float
    minimum_hour: int
    minimum: float
    clipped_hours: int


def forecast_day(service, observations):
    if (len(observations) != 24 or 'hr' not in observations
            or observations['hr'].tolist() != list(range(24))):
        raise InputError('A complete forecast requires hours 0 through 23 in order.')
    if any(field not in observations or observations[field].nunique(dropna=False) != 1
           for field in ['season', 'workingday']):
        raise InputError('Season and day type must remain the same for all 24 hours.')
    try:
        prediction = service.predict(observations)
    except InputError as error:
        raise InputError('No daily total was generated. Check all 24 rows: weather must be an integer code 1–4; '
                         'temp, hum and windspeed must be finite values in [0,1], with no empty cells. '
                         'Season must be 1–4 and workingday 0 or 1.') from error
    values = prediction.prediction_nonnegative
    # argmax/argmin retiennent la première heure chronologique en cas d'égalité.
    peak_hour, minimum_hour = int(np.argmax(values)), int(np.argmin(values))
    return Forecast(output_table(observations, prediction), prediction, float(values.sum()), float(values.mean()),
                    peak_hour, float(values[peak_hour]), minimum_hour, float(values[minimum_hour]),
                    int(np.count_nonzero(prediction.prediction_raw < 0)))
