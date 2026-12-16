"""Intégration finale : cohérence des archives et notebook réellement exécuté."""
import ast
import json
from pathlib import Path

import nbformat

from scripts.audit_scientific_consistency import audit_scientific_consistency
from scripts.validate_data_dictionary import strict_json_load

ROOT = Path(__file__).resolve().parents[1]


def test_readonly_scientific_audit_cannot_retrain_or_open_new_campaign(monkeypatch):
    from src.linear_regression import LinearRegressionScratch
    from src.preprocessing import BikeSharePreprocessor
    import src.training
    import src.evaluation
    def forbidden(*args, **kwargs):
        raise AssertionError('Audit en lecture seule : entraînement et campagne interdits')
    monkeypatch.setattr(LinearRegressionScratch, 'fit', forbidden)
    monkeypatch.setattr(BikeSharePreprocessor, 'fit', forbidden)
    monkeypatch.setattr(src.training, 'run_training', forbidden)
    monkeypatch.setattr(src.evaluation, 'run_evaluation', forbidden)
    result = audit_scientific_consistency(ROOT)
    assert result['status'] == 'PASS' and not result['new_training']
    assert not result['new_test_evaluation_campaign']
    assert result['preprocessing']['V2']['fitted_samples'] == 12163
    assert result['prediction_example']['raw'] == 26.095724856285692


def test_academic_notebook_executed_outputs_match_frozen_artifacts():
    notebook = nbformat.read(ROOT/'notebooks/BikeShare_Demand_AI.ipynb', as_version=4)
    nbformat.validate(notebook)
    assert notebook.metadata.kernelspec.name == 'bikeshare-demand'
    cells = [cell for cell in notebook.cells if cell.cell_type == 'code']
    assert len(cells) == 21
    assert [cell.execution_count for cell in cells] == list(range(1, 22))
    assert not [output for cell in cells for output in cell.outputs if output.output_type == 'error']
    headings = '\n'.join(cell.source for cell in notebook.cells if cell.cell_type == 'markdown')
    assert all(f'## {number}. ' in headings for number in range(1, 24))
    fit_calls = [node for cell in cells for node in ast.walk(ast.parse(cell.source))
                 if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == 'fit']
    assert len(fit_calls) == 1
    outputs = ''.join(output.get('text', '') for cell in cells for output in cell.outputs
                      if output.output_type == 'stream')
    marker = 'ACADEMIC_NOTEBOOK_VALIDATION='
    receipt = json.loads(next(line[len(marker):] for line in outputs.splitlines() if line.startswith(marker)))
    evaluation = strict_json_load(ROOT/'reports/evaluation_summary.json')
    assert receipt['v2_test_raw'] == evaluation['comparisons']['V2']['raw']
    assert receipt['v2_test_nonnegative'] == evaluation['comparisons']['V2']['non_negative']
    assert receipt['status'] == 'PASS' and receipt['synthetic_fit_samples'] == 21
    assert receipt['gradient_max_absolute_error'] < 2e-6
    assert not receipt['bikeshare_training_executed'] and not receipt['new_test_campaign']
