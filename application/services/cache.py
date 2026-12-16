"""Cache Streamlit indexé par les empreintes réelles des fichiers utilisés."""
import streamlit as st

from application.services.inference import ROOT, ModelService, bundle_fingerprint
from application.services.data import (file_fingerprint, read_reports, read_training_data, read_test_predictions)

REPORT_FILES = ('models/trained/model_registry.json','reports/training_summary.json',
    'reports/evaluation_summary.json','reports/model_test_predictions.csv',
    'models/trained/evaluation_receipt.json','config/split_spec.json','docs/data_dictionary.json')


@st.cache_resource(show_spinner='Verifying the saved model…')
def _model(root, fingerprint):
    return ModelService(root)


def get_model():
    return _model(str(ROOT), bundle_fingerprint(ROOT))


@st.cache_data(show_spinner=False)
def _reports(root, fingerprint):
    return read_reports(root)


def get_reports():
    return _reports(str(ROOT),file_fingerprint(REPORT_FILES))


@st.cache_data(show_spinner=False)
def _training(root, fingerprint):
    return read_training_data(root)


def get_training():
    return _training(str(ROOT),file_fingerprint(('data/raw/hour.csv','data/processed/manifest.json','config/split_spec.json')))


@st.cache_data(show_spinner=False)
def _predictions(root, fingerprint):
    return read_test_predictions(root)


def get_test_predictions():
    return _predictions(str(ROOT),file_fingerprint(REPORT_FILES))
