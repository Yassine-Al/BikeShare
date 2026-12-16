"""Métriques de régression NumPy ; R² indéfini pour une cible constante."""
import numpy as np


def _pair(y, prediction):
    arrays = []
    for name, values in [('y', y), ('prediction', prediction)]:
        array = np.asarray(values)
        if array.ndim != 1 or array.size == 0 or array.dtype.kind not in 'iuf':
            raise ValueError(f'{name} doit être un vecteur réel non vide')
        array = array.astype(np.float64, copy=False)
        if not np.isfinite(array).all():
            raise ValueError(f'{name} contient une valeur non finie')
        arrays.append(array)
    if arrays[0].shape != arrays[1].shape:
        raise ValueError('Les vecteurs doivent avoir les mêmes dimensions')
    return arrays


def regression_metrics(y, prediction):
    """Renvoyer MAE/MSE/RMSE/R² ; R² vaut None si SS_tot=0, sans convention cachée."""
    target, estimate = _pair(y, prediction)
    with np.errstate(over='raise', invalid='raise', divide='raise'):
        residual = target-estimate
        mae = float(np.mean(np.abs(residual)))
        mse = float(np.mean(residual**2))
        total = float(np.sum((target-target.mean())**2))
        r2 = None if total == 0 else float(1-np.sum(residual**2)/total)
        result = {'mae': mae, 'mse': mse, 'rmse': float(np.sqrt(mse)), 'r2': r2}
    if any(value is not None and not np.isfinite(value) for value in result.values()):
        raise FloatingPointError('Métrique non finie')
    return result


def mean_absolute_error(y, prediction):
    return regression_metrics(y, prediction)['mae']


def mean_squared_error(y, prediction):
    return regression_metrics(y, prediction)['mse']


def root_mean_squared_error(y, prediction):
    return regression_metrics(y, prediction)['rmse']


def r2_score(y, prediction):
    result = regression_metrics(y, prediction)['r2']
    if result is None:
        raise ValueError('R² mathématique indéfini : cible constante ou une seule observation')
    return result
