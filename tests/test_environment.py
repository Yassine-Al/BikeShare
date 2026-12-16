"""Vérifications simples de l'environnement, sans données ni modèle du projet."""

import importlib
import json
from pathlib import Path
import sys

import pytest


@pytest.mark.parametrize(
    "module_name",
    [
        "numpy",
        "pandas",
        "matplotlib",
        "seaborn",
        "sklearn",
        "jupyterlab",
        "ipykernel",
        "nbconvert",
        "streamlit",
        "plotly",
        "pytest",
    ],
)
def test_direct_dependency_import(module_name):
    """Chaque dépendance doit être importable depuis cet environnement virtuel."""
    imported_module = importlib.import_module(module_name)
    module_path = Path(imported_module.__file__).resolve()
    site_packages = (Path(sys.prefix) / "Lib" / "site-packages").resolve()
    assert module_path.is_relative_to(site_packages)


def test_numpy_vector_addition():
    """Vérifier une addition sur des valeurs fictives connues."""
    import numpy as np

    result = np.array([1.0, 2.0]) + np.array([3.0, 4.0])
    np.testing.assert_array_equal(result, [4.0, 6.0])
    assert np.isfinite(result).all()


def test_pandas_mean():
    """Vérifier les dimensions et une moyenne d'un petit tableau de validation."""
    import pandas as pd

    validation_frame = pd.DataFrame({"validation_value": [2.0, 4.0, 6.0]})
    assert validation_frame.shape == (3, 1)
    assert validation_frame["validation_value"].mean() == pytest.approx(4.0)


def test_mean_absolute_error():
    """Les erreurs absolues 1, 0 et 2 ont une moyenne de 1."""
    from sklearn.metrics import mean_absolute_error

    assert mean_absolute_error([1, 2, 3], [2, 2, 5]) == pytest.approx(1.0)


def test_plotly_json_serialization():
    """Vérifier que les valeurs d'une figure sont conservées dans son JSON."""
    import plotly.graph_objects as go

    validation_figure = go.Figure(go.Scatter(x=[1, 2], y=[3, 4]))
    serialized_figure = json.loads(validation_figure.to_json())
    assert serialized_figure["data"][0]["type"] == "scatter"
    assert serialized_figure["data"][0]["y"] == [3, 4]
