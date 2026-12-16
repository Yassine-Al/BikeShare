"""Tests hors ligne sur des données fictives, sans modification des sources UCI."""

import json
from pathlib import Path
import zipfile

import numpy as np
import pandas as pd
import pytest

from src import data_inspection as inspection


@pytest.fixture
def hourly() -> pd.DataFrame:
    """Trois heures fictives d'un lundi, avec compteurs cohérents."""
    return pd.DataFrame([
        [index+1, "2011-01-03", 1, 0, 1, index, 0, 1, 1, 1, .5, .5, .4, .2, 1, 2, 3]
        for index in range(3)], columns=inspection.HOUR_COLUMNS)


@pytest.fixture
def daily(hourly) -> pd.DataFrame:
    """Référence fictive dont les trois compteurs totalisent les trois heures."""
    result = hourly.iloc[[0]].drop(columns="hr").copy()
    result.loc[:, inspection.COUNTERS] = [3, 6, 9]
    return result


def test_conforming_dataset(hourly):
    result = inspection.inspect_frame(hourly)
    assert result["column_order_matches"]
    assert all(d["status"]=="PASS" for d in result["domains"].values())
    assert all(m["missing_count"]==0 for m in result["missing"].values())


def test_required_column_missing(hourly):
    result = inspection.inspect_frame(hourly.drop(columns="temp"))
    assert result["missing_columns"]==["temp"]
    assert not result["column_order_matches"]


def test_invalid_numeric_type(hourly):
    frame = hourly.astype({"cnt":"object"})
    frame.loc[0,"cnt"]="invalide"
    assert inspection.check_domains(frame)["cnt"]["nonnumeric_count"]==1


def test_missing_value(hourly):
    hourly.loc[0,"temp"]=np.nan
    result = inspection.inspect_missing(hourly)["temp"]
    assert result["missing_count"]==1
    assert result["missing_percent"]==pytest.approx(100/3)
    assert result["non_missing_count"]==2


def test_infinite_value(hourly):
    hourly.loc[0,"temp"]=np.inf
    result = inspection.check_domains(hourly)["temp"]
    assert result["infinite_count"]==result["out_of_domain_count"]==1
    assert result["status"]=="FAIL"


def test_exact_duplicate(hourly):
    frame = pd.concat([hourly,hourly.iloc[[0]]],ignore_index=True)
    result = inspection.duplicate_details(frame)
    assert result["duplicate_count"]==1 and result["involved_rows"]==2


def test_duplicate_identifier(hourly):
    hourly.loc[1,"instant"]=hourly.loc[0,"instant"]
    assert inspection.duplicate_details(hourly,["instant"])["duplicate_count"]==1
    assert inspection.duplicate_details(hourly)["duplicate_count"]==0


def test_duplicate_timestamp(hourly):
    hourly.loc[1,"hr"]=0
    result = inspection.inspect_temporal(hourly)
    assert result["duplicate_timestamps"]==1
    assert result["unique_timestamps"]==2


def test_hour_outside_domain(hourly):
    hourly.loc[0,"hr"]=24
    assert inspection.check_domains(hourly)["hr"]["out_of_domain_count"]==1
    assert inspection.inspect_temporal(hourly)["invalid_timestamps"]==1


def test_invalid_category(hourly):
    hourly.loc[0,"season"]=5
    assert inspection.check_domains(hourly)["season"]["out_of_domain_count"]==1


def test_negative_counter(hourly):
    hourly.loc[0,"cnt"]=-1
    assert inspection.check_domains(hourly)["cnt"]["out_of_domain_count"]==1


def test_invalid_date(hourly):
    hourly.loc[0,"dteday"]="2011-02-29"
    assert inspection.check_domains(hourly)["dteday"]["out_of_domain_count"]==1
    assert inspection.inspect_temporal(hourly)["invalid_dates"]==1


def test_missing_hour(hourly):
    result = inspection.inspect_temporal(hourly.iloc[[0,2]])
    assert result["theoretical_slots"]==3 and result["missing_count"]==1
    assert result["missing_timestamps"]==["2011-01-03T01:00:00"]


def test_duplicate_does_not_hide_gap(hourly):
    hourly.loc[1,"hr"]=0
    result = inspection.inspect_temporal(hourly)
    assert result["observed_rows"]==result["theoretical_slots"]==3
    assert result["missing_count"]==1 and result["duplicate_timestamps"]==1


def test_incorrect_count_relation(hourly):
    hourly.loc[0,"cnt"]=4
    result = inspection.check_relations(hourly)["cnt_sum"]
    assert result["correct_count"]==2 and result["incorrect_count"]==1


def test_incorrect_workingday(hourly):
    hourly.loc[0,"workingday"]=0
    assert inspection.check_relations(hourly)["workingday"]["incorrect_count"]==1


@pytest.mark.parametrize("column,value,relation",[("yr",1,"year"),("mnth",2,"month"),("weekday",2,"weekday")])
def test_calendar_relationship(hourly,column,value,relation):
    hourly.loc[0,column]=value
    assert inspection.check_relations(hourly)[relation]["incorrect_count"]==1


def test_weekday_convention_sunday_zero(hourly):
    result = inspection.check_relations(hourly)
    assert result["weekday"]["correct_count"]==3
    assert result["monday_zero_mismatch_count"]==3


def test_daily_aggregation_matches(hourly,daily):
    result = inspection.compare_hourly_daily(hourly,daily)
    assert result["status"]=="PASS" and result["common_dates"]==1
    assert all(c["maximum_absolute_difference"]==0 for c in result["counters"].values())


def test_daily_aggregation_differs(hourly,daily):
    daily.loc[0,"cnt"]=10
    result = inspection.compare_hourly_daily(hourly,daily)
    assert result["status"]=="WARNING"
    assert result["counters"]["cnt"]["maximum_absolute_difference"]==1
    assert result["differences"][0]["daily_value"]==10


def test_dates_only_in_one_file(hourly,daily):
    daily.loc[0,"dteday"]="2011-01-04"
    result = inspection.compare_hourly_daily(hourly,daily)
    assert result["common_dates"]==0
    assert result["dates_only_hour"]==["2011-01-03"]
    assert result["dates_only_day"]==["2011-01-04"]


def test_input_frames_preserved(hourly,daily):
    before_hour=hourly.copy(deep=True); before_day=daily.copy(deep=True)
    inspection.inspect_frame(hourly)
    inspection.check_relations(hourly)
    inspection.inspect_temporal(hourly)
    inspection.compare_hourly_daily(hourly,daily)
    pd.testing.assert_frame_equal(hourly,before_hour)
    pd.testing.assert_frame_equal(daily,before_day)


def test_csv_readonly_and_textual_missing(tmp_path):
    path=tmp_path/"fictive.csv"
    original=b"value,other\r\n0,1\r\n,2\r\n   ,3\r\nNA,4\r\n?,5\r\n"
    path.write_bytes(original)
    frame,raw,layout=inspection.load_csv_readonly(path)
    checks=inspection.inspect_missing(frame,raw)["value"]
    assert checks["missing_count"]==4
    assert checks["empty_strings"]==1 and checks["whitespace_only"]==1
    assert checks["textual_markers"]==2 and checks["valid_zero_count"]==1
    assert path.read_bytes()==original and layout["records"]==5


def test_malformed_csv_detected(tmp_path):
    path=tmp_path/"malformed.csv"; path.write_text("a,b\n1,2,3\n",encoding="utf-8")
    assert len(inspection.inspect_csv_layout(path)["malformed_rows"])==1
    with pytest.raises(ValueError,match="mal formées"):
        inspection.load_csv_readonly(path)


def test_duplicate_csv_columns_detected(tmp_path):
    path=tmp_path/"duplicate.csv"; path.write_text("a,a\n1,2\n",encoding="utf-8")
    assert inspection.inspect_csv_layout(path)["duplicate_columns"]==["a"]
    with pytest.raises(ValueError,match="dupliquées"):
        inspection.load_csv_readonly(path)


def test_noninteger_counter(hourly):
    frame=hourly.astype({"cnt":"float64"}); frame.loc[0,"cnt"]=1.5
    assert inspection.check_domains(frame)["cnt"]["noninteger_count"]==1


def test_missing_calendar_day_reported(hourly):
    hourly.loc[2,"dteday"]="2011-01-05"
    result=inspection.inspect_temporal(hourly)
    counts={d['dteday']:d['observed_hours'] for d in result['day_counts']}
    assert counts["2011-01-04"]==0
    assert result["days_under_24"]==3


def make_fictive_project(root: Path,hourly: pd.DataFrame,daily: pd.DataFrame) -> None:
    """Préparer uniquement sous tmp_path des sources fictives cohérentes et leur ZIP."""
    raw=root/"data/raw"; raw.mkdir(parents=True)
    hourly.to_csv(raw/"hour.csv",index=False)
    daily.to_csv(raw/"day.csv",index=False)
    (raw/"Readme.txt").write_text("Sources fictives pour les tests",encoding="utf-8")
    with zipfile.ZipFile(raw/"bike-sharing-dataset.zip","w") as archive:
        for name in ["hour.csv","day.csv","Readme.txt"]: archive.write(raw/name,arcname=name)
    files={p.name:{"sha256":inspection.sha256_file(p),"size_bytes":p.stat().st_size} for p in raw.iterdir()}
    (raw/"dataset_metadata.json").write_text(json.dumps({"integrity_status":"PASS","files":files}),encoding="utf-8")


def test_valid_json_reports_and_missing_csv(tmp_path,hourly,daily):
    make_fictive_project(tmp_path,hourly.iloc[[0,2]],daily)
    report=inspection.audit_dataset(tmp_path)
    inspection.write_reports(report,tmp_path/"reports")
    path=tmp_path/"reports/data_quality_report.json"
    result=json.loads(path.read_text(encoding="utf-8"),parse_constant=lambda value:pytest.fail(value))
    assert result["technical_status"]=="PASS"
    assert result["files"]["hour.csv"]["temporal"]["missing_count"]==1
    missing=pd.read_csv(tmp_path/"reports/missing_hours.csv")
    assert missing.shape==(1,3) and missing.loc[0,"hr"]==1
    assert (tmp_path/"reports/data_quality_report.md").stat().st_size>0


def test_nonfinite_json_serialization():
    encoded=json.dumps(inspection.json_safe({"nan":np.nan,"inf":np.inf,"value":np.int64(2)}),allow_nan=False)
    assert json.loads(encoded)=={"nan":None,"inf":"Infinity","value":2}


def test_integrity_mismatch_stops_inspection(tmp_path,hourly,daily):
    make_fictive_project(tmp_path,hourly,daily)
    with (tmp_path/"data/raw/hour.csv").open("ab") as target: target.write(b"alteration")
    with pytest.raises(ValueError,match="Intégrité compromise"):
        inspection.audit_dataset(tmp_path)
    assert not (tmp_path/"reports").exists()
