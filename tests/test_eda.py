"""Tests essentiels sur données fictives : frontières, protection et calculs."""
import copy
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src import eda
from src.data_inspection import HOUR_COLUMNS, sha256_file


@pytest.fixture
def source(tmp_path):
    """Dix observations fictives ; les holdouts portent des champs non numériques."""
    dates = ['2011-01-01']*2 + ['2011-01-02']*4 + ['2011-01-03']*2 + ['2011-01-04', '2011-01-05']
    hours = [0, 1, 0, 1, 2, 3, 0, 1, 0, 0]
    records = [[i+1, date, 1, 0, 1, hours[i], 0, i % 7, i % 2, 1,
                .1+i*.01, .2+i*.02, .3+i*.01, .1, 1, i+1, i+2]
               for i, date in enumerate(dates)]
    frame = pd.DataFrame(records, columns=HOUR_COLUMNS)
    # Égalités : cumuls 6/8 autour de 7 ; 8/9 autour de 8,5.
    path = tmp_path / 'hour.csv'
    frame.to_csv(path, index=False)
    split = eda.split_from_source(path)
    return path, split


def test_nearest_boundaries_earliest_ties_and_complete_dates(source):
    path, split = source
    parts = split['partitions']
    assert parts['train']['end_date'] == '2011-01-02'
    assert parts['validation']['end_date'] == '2011-01-03'
    assert [p['observations'] for p in parts.values()] == [6, 2, 2]
    assert sum(p['fraction'] for p in parts.values()) == pytest.approx(1)
    assert parts['train']['end_date'] < parts['validation']['start_date']
    assert parts['validation']['end_date'] < parts['test']['start_date']
    assert split['source_sha256'] == sha256_file(path)


def test_split_reads_only_dates_and_ignores_target(source, monkeypatch):
    path, first = source
    original_read_csv = pd.read_csv
    observed_usecols = []
    def inspect_read(*args, **kwargs):
        observed_usecols.append(kwargs.get('usecols'))
        return original_read_csv(*args, **kwargs)
    frame = original_read_csv(path)
    frame['cnt'] = 999999
    frame['temp'] = -12345
    frame.to_csv(path, index=False)
    monkeypatch.setattr(pd, 'read_csv', inspect_read)
    second = eda.split_from_source(path)
    assert observed_usecols == [['dteday']]
    assert first['partitions'] == second['partitions']
    assert first['source_sha256'] != second['source_sha256']


def test_split_rejects_insufficient_dates_and_invalid_calendar():
    with pytest.raises(ValueError, match='trois dates'):
        eda.determine_split(pd.Series(['2011-01-01', '2011-01-02'], name='dteday'), 'fictive')
    with pytest.raises(ValueError):
        eda.determine_split(pd.Series(['2011-02-30']*3, name='dteday'), 'fictive')


def test_holdout_fields_never_converted_or_analyzed(source):
    path, split = source
    frame = pd.read_csv(path).astype({'cnt': 'object', 'temp': 'object'})
    frame.loc[6:, ['cnt', 'temp']] = 'DO_NOT_ANALYZE'
    frame.to_csv(path, index=False)
    split = eda.split_from_source(path)
    before = path.read_bytes()
    train = eda.load_training_data(path, split)
    result = eda.compute_eda(train, split)
    assert len(train) == 6
    assert result['descriptive']['cnt']['mean'] == pytest.approx(4.5)
    assert result['descriptive']['cnt']['maximum'] == 7
    assert path.read_bytes() == before
    assert result['scope'] == 'train_only'


def test_analysis_rejects_holdout_and_incomplete_membership(source):
    path, split = source
    train = eda.load_training_data(path, split)
    contaminated = train.copy()
    contaminated.loc[0, 'dteday'] = split['partitions']['test']['start_date']
    with pytest.raises(ValueError, match='validation/test'):
        eda.compute_eda(contaminated, split)
    with pytest.raises(ValueError, match='Effectif'):
        eda.compute_eda(train.iloc[:-1], split)


def test_descriptive_statistics_and_no_categorical_correlations(source):
    path, split = source
    train = eda.load_training_data(path, split)
    before = train.copy(deep=True)
    result = eda.compute_eda(train, split)
    stats = result['descriptive']['cnt']
    assert stats['median'] == 4.5
    assert stats['std_ddof_1'] == pytest.approx(np.std([2, 3, 4, 5, 6, 7], ddof=1))
    assert stats['q1'] == 3.25 and stats['q3'] == 5.75
    assert set(result['correlations']['pearson']) == set(eda.QUANTITATIVE)
    assert not set(['hr', 'season', 'casual', 'registered']) & set(result['correlations']['pearson'])
    assert result['categorical_frequencies']['weathersit']['4'] == 0
    pd.testing.assert_frame_equal(train, before)


def test_configuration_is_not_silently_rewritten(source, tmp_path):
    path, split = source
    root = tmp_path / 'project'
    (root / 'data/raw').mkdir(parents=True)
    (root / 'config').mkdir()
    (root / 'data/raw/hour.csv').write_bytes(path.read_bytes())
    assert eda.ensure_split(root) == split
    config = root / 'config/split_spec.json'
    original = config.read_bytes()
    assert eda.ensure_split(root) == split and config.read_bytes() == original
    corrupt = copy.deepcopy(split)
    corrupt['partitions']['train']['observations'] += 1
    config.write_text(json.dumps(corrupt), encoding='utf-8')
    with pytest.raises(ValueError, match='aucune réécriture'):
        eda.ensure_split(root)
    assert json.loads(config.read_text()) == corrupt


def test_json_strict_with_undefined_correlation_and_png_export(source, tmp_path):
    path, split = source
    train = eda.load_training_data(path, split)
    result = eda.compute_eda(train, split)
    # windspeed est constante dans cette fixture : corrélation indéfinie => null.
    assert result['correlations']['pearson']['windspeed']['cnt'] is None
    assert json.loads(json.dumps(result, allow_nan=False)) == result
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from PIL import Image
    figure, ax = plt.subplots(figsize=(3, 2))
    ax.plot([0, 1], [1, 2])
    target = tmp_path / 'validation.png'
    eda.save_figure(figure, target)
    with Image.open(target) as image:
        assert image.format == 'PNG' and min(image.size) > 300
        assert image.info['dpi'][0] == pytest.approx(300, abs=.1)
        image.verify()
    assert figure.number not in plt.get_fignums()
