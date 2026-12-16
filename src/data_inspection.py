"""Audit de qualité en lecture seule ; aucune donnée nettoyée ou imputée."""

from __future__ import annotations

import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
from typing import Any
import zipfile

import numpy as np
import pandas as pd


HOUR_COLUMNS = "instant,dteday,season,yr,mnth,hr,holiday,weekday,workingday,weathersit,temp,atemp,hum,windspeed,casual,registered,cnt".split(",")
DAY_COLUMNS = [column for column in HOUR_COLUMNS if column != "hr"]
COUNTERS = ["casual", "registered", "cnt"]
NORMALIZED = ["temp", "atemp", "hum", "windspeed"]
MISSING_MARKERS = {"na", "n/a", "nan", "null", "none", "missing", "?", "<na>", "nat"}
CATEGORIES = {"season": {1, 2, 3, 4}, "yr": {0, 1}, "mnth": set(range(1, 13)),
              "hr": set(range(24)), "holiday": {0, 1}, "weekday": set(range(7)),
              "workingday": {0, 1}, "weathersit": {1, 2, 3, 4}}
DOCUMENTATION_URL = "https://archive.ics.uci.edu/dataset/275/bike-sharing-dataset"


def sha256_file(path: Path) -> str:
    """Calculer une empreinte locale sans écrire le fichier."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as source:
        for chunk in iter(lambda: source.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_sources(project_root: Path) -> dict[str, dict[str, Any]]:
    """Arrêter l'audit si les sources diffèrent des métadonnées d'acquisition."""
    raw = Path(project_root) / "data/raw"
    metadata_path = raw / "dataset_metadata.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    required = ["bike-sharing-dataset.zip", "hour.csv", "day.csv", "Readme.txt"]
    if metadata.get("integrity_status") != "PASS":
        raise ValueError("Acquisition non validée")
    inventory = {}
    for name in [*required, "dataset_metadata.json"]:
        path = raw / name
        item = {"path": f"data/raw/{name}", "size_bytes": path.stat().st_size,
                "sha256": sha256_file(path)}
        if name in required:
            previous = metadata["files"][name]
            if item["sha256"] != previous["sha256"] or item["size_bytes"] != previous["size_bytes"]:
                raise ValueError(f"Intégrité compromise : {name}")
        inventory[name] = item
    with zipfile.ZipFile(raw / required[0]) as archive:
        if archive.testzip() is not None:
            raise ValueError("CRC de l'archive invalide")
        for name in required[1:]:
            if (raw / name).read_bytes() != archive.read(name):
                raise ValueError(f"Octets différents de l'archive : {name}")
    return inventory


def inspect_csv_layout(path: Path) -> dict[str, Any]:
    """Contrôler les lignes et l'en-tête avant toute inférence Pandas."""
    with Path(path).open(encoding="utf-8", newline="") as source:
        reader = csv.reader(source, strict=True)
        header = next(reader)
        malformed = []
        records = 0
        for record in reader:
            records += 1
            if len(record) != len(header):
                malformed.append({"csv_record": records + 1, "ending_physical_line": reader.line_num,
                                  "fields": len(record)})
    return {"header": header, "records": records, "malformed_rows": malformed,
            "duplicate_columns": sorted({name for name in header if header.count(name) > 1}),
            "unexpected_header_characters": [name for name in header if not re.fullmatch(r"[a-z_]+", name)]}


def load_csv_readonly(path: Path) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Charger deux vues en mémoire : types inférés et chaînes brutes préservées."""
    layout = inspect_csv_layout(path)
    if layout["malformed_rows"] or layout["duplicate_columns"]:
        raise ValueError(f"CSV ambigu, lignes mal formées ou colonnes dupliquées : {layout}")
    frame = pd.read_csv(path)
    raw = pd.read_csv(path, dtype=str, keep_default_na=False, na_filter=False)
    return frame, raw, layout


def parse_dates(values: pd.Series) -> pd.Series:
    """Valider strictement YYYY-MM-DD ; conserver NaT en mémoire pour les échecs."""
    strings = values.astype("string")
    strict = strings.str.fullmatch(r"\d{4}-\d{2}-\d{2}", na=False)
    return pd.to_datetime(strings.where(strict), format="%Y-%m-%d", errors="coerce")


def inspect_missing(frame: pd.DataFrame, raw: pd.DataFrame | None = None) -> dict[str, Any]:
    """Distinguer NA, chaînes vides, espaces, marqueurs et zéros valides."""
    strings = frame.astype("string") if raw is None else raw.astype("string")
    result = {}
    for column in frame.columns:
        values = strings[column]
        empty = values.eq("").to_numpy(dtype=bool, na_value=False)
        whitespace = values.str.fullmatch(r"\s+", na=False).to_numpy(dtype=bool, na_value=False)
        markers = values.str.strip().str.lower().isin(MISSING_MARKERS).to_numpy(dtype=bool)
        missing = frame[column].isna().to_numpy() | empty | whitespace | markers
        numeric = pd.to_numeric(frame[column], errors="coerce")
        result[column] = {"missing_count": int(missing.sum()),
            "missing_percent": float(100 * missing.mean()) if len(frame) else 0.0,
            "non_missing_count": int((~missing).sum()), "pandas_na_count": int(frame[column].isna().sum()),
            "empty_strings": int(empty.sum()), "whitespace_only": int(whitespace.sum()),
            "textual_markers": int(markers.sum()),
            "valid_zero_count": int((numeric.eq(0).to_numpy(dtype=bool, na_value=False) & ~missing).sum())}
    return result


def check_domains(frame: pd.DataFrame) -> dict[str, Any]:
    """Vérifier les domaines sémantiques sans changer les types d'entrée."""
    result = {}
    for column in frame.columns:
        if column not in HOUR_COLUMNS:
            continue
        observed = frame[column]
        if column == "dteday":
            dates = parse_dates(observed)
            invalid = dates.isna() & observed.notna()
            valid = dates[dates.notna()]
            minimum = str(valid.min().date()) if len(valid) else None
            maximum = str(valid.max().date()) if len(valid) else None
            expected = "date valide YYYY-MM-DD"
            nonnumeric = infinite = noninteger = 0
        else:
            values = pd.to_numeric(observed, errors="coerce")
            finite = pd.Series(np.isfinite(values.to_numpy(dtype=float, na_value=np.nan)), index=frame.index)
            invalid = observed.notna() & ~finite
            nonnumeric = int((observed.notna() & values.isna()).sum())
            infinite = int(np.isinf(values.to_numpy(dtype=float, na_value=np.nan)).sum())
            noninteger = 0
            if column in NORMALIZED:
                expected = "réel normalisé dans [0, 1] ; conventions physiques documentées séparément"
                invalid |= finite & ~values.between(0, 1)
            else:
                noninteger = int((finite & values.mod(1).ne(0)).sum())
                invalid |= finite & values.mod(1).ne(0)
                expected = "entier (identifiant)"
                if column in CATEGORIES:
                    expected = "entier dans {" + ", ".join(map(str, sorted(CATEGORIES[column]))) + "}"
                    invalid |= finite & ~values.isin(CATEGORIES[column])
                elif column in COUNTERS:
                    expected = "entier >= 0"
                    invalid |= finite & values.lt(0)
            valid = values[finite]
            minimum = valid.min() if len(valid) else None
            maximum = valid.max() if len(valid) else None
        count = int(invalid.sum())
        result[column] = {"observed_dtype": str(observed.dtype), "expected_domain": expected,
            "minimum": minimum, "maximum": maximum, "distinct_count": int(observed.nunique()),
            "out_of_domain_count": count, "nonnumeric_count": nonnumeric,
            "infinite_count": infinite, "noninteger_count": noninteger,
            "invalid_examples": frame.loc[invalid].head(5).to_dict(orient="records"),
            "status": "PASS" if count == 0 else "FAIL"}
    return result


def duplicate_details(frame: pd.DataFrame, keys: list[str] | None = None) -> dict[str, Any]:
    """Distinguer les répétitions après la première ligne et toutes les lignes impliquées."""
    if keys and not set(keys).issubset(frame.columns):
        return {"status": "NOT_RUN", "reason": "Colonnes nécessaires absentes"}
    repeated = frame.duplicated(subset=keys)
    involved = frame.duplicated(subset=keys, keep=False)
    return {"duplicate_count": int(repeated.sum()), "involved_rows": int(involved.sum()),
            "examples": frame.loc[involved].head(5).to_dict(orient="records"),
            "status": "PASS" if not repeated.any() else "FAIL"}


def inspect_frame(frame: pd.DataFrame, hourly: bool = True,
                  raw: pd.DataFrame | None = None, layout: dict | None = None) -> dict[str, Any]:
    """Rassembler les contrôles structurels, de complétude et de domaines."""
    expected = HOUR_COLUMNS if hourly else DAY_COLUMNS
    strings = frame.astype("string") if raw is None else raw.astype("string")
    characters = {}
    for column in frame.columns:
        values = strings[column]
        characters[column] = {
            "surrounding_whitespace": int(values.ne(values.str.strip()).sum()),
            "any_whitespace": int(values.str.contains(r"\s", na=False).sum()),
            "non_ascii_or_control": int(values.str.contains(r"[^\x20-\x7e]", na=False).sum()),
            "unexpected_field_characters": int(values.str.contains(
                r"[^0-9-]" if column == "dteday" else r"[^0-9.eE+\-]", na=False).sum())}
    missing = inspect_missing(frame, raw)
    return {"rows": len(frame), "column_count": len(frame.columns), "columns": list(frame.columns),
        "column_order_matches": list(frame.columns) == expected,
        "missing_columns": [c for c in expected if c not in frame.columns],
        "extra_columns": [c for c in frame.columns if c not in expected],
        "duplicate_columns": list(frame.columns[frame.columns.duplicated()]),
        "detected_dtypes": {c: str(frame[c].dtype) for c in frame.columns},
        "expected_types": {c: "date YYYY-MM-DD" if c == "dteday" else "réel normalisé" if c in NORMALIZED else "entier" for c in expected},
        "entirely_empty_columns": [c for c in frame.columns if missing[c]['missing_count'] == len(frame)],
        "constant_columns": [c for c in frame.columns if frame[c].nunique() == 1],
        "characters": characters, "csv_layout": layout,
        "missing": missing, "domains": check_domains(frame),
        "duplicates": {"exact": duplicate_details(frame), "instant": duplicate_details(frame, ["instant"]),
            "temporal": duplicate_details(frame, ["dteday", "hr"] if hourly else ["dteday"])}}


def relation_summary(frame: pd.DataFrame, correct: pd.Series) -> dict[str, Any]:
    """Compter une conformité sur toutes les observations, sans ignorer les échecs."""
    mask = correct.to_numpy(dtype=bool, na_value=False)
    passed = int(mask.sum())
    return {"checked_rows": len(frame), "correct_count": passed,
            "incorrect_count": len(frame) - passed,
            "compliance_percent": float(100 * passed / len(frame)) if len(frame) else None,
            "examples": frame.loc[~mask].head(5).to_dict(orient="records"),
            "status": "PASS" if passed == len(frame) else "FAIL"}


def check_relations(frame: pd.DataFrame) -> dict[str, Any]:
    """Vérifier comptes, calendrier et jours ouvrables, avec dimanche codé zéro."""
    required = {*COUNTERS, "dteday", "yr", "mnth", "weekday", "workingday", "holiday"}
    if not required.issubset(frame.columns):
        return {"status": "NOT_RUN", "reason": "Colonnes nécessaires absentes"}
    values = {column: pd.to_numeric(frame[column], errors="coerce") for column in required - {"dteday"}}
    dates = parse_dates(frame.dteday)
    sunday_zero = (dates.dt.day_of_week + 1) % 7
    expected_working = (~sunday_zero.isin([0, 6])) & values["holiday"].eq(0)
    counts_finite = pd.Series(np.isfinite(pd.DataFrame({c: values[c] for c in COUNTERS}).to_numpy(dtype=float, na_value=np.nan)).all(axis=1), index=frame.index)
    return {
        "cnt_sum": relation_summary(frame, counts_finite & values["cnt"].eq(values["casual"] + values["registered"])),
        "year": relation_summary(frame, dates.notna() & values["yr"].eq(dates.dt.year - 2011)),
        "month": relation_summary(frame, dates.notna() & values["mnth"].eq(dates.dt.month)),
        "weekday": relation_summary(frame, dates.notna() & values["weekday"].eq(sunday_zero)),
        "workingday": relation_summary(frame, dates.notna() & values["holiday"].isin([0, 1])
            & values["weekday"].eq(sunday_zero) & values["workingday"].eq(expected_working.astype(int))),
        "weekday_convention": "0=dimanche, 1=lundi, ..., 6=samedi ; vérifiée par comparaison aux dates",
        "monday_zero_mismatch_count": int((~values["weekday"].eq(dates.dt.day_of_week)).sum())}


def inspect_temporal(frame: pd.DataFrame, hourly: bool = True) -> dict[str, Any]:
    """Comparer les timestamps naïfs à une grille ; ne créer aucune observation."""
    if "dteday" not in frame or (hourly and "hr" not in frame):
        return {"status": "NOT_RUN", "reason": "Colonnes temporelles absentes"}
    dates = parse_dates(frame.dteday)
    if hourly:
        hours = pd.to_numeric(frame.hr, errors="coerce")
        valid_hours = hours.isin(range(24))
        timestamps = dates + pd.to_timedelta(hours.where(valid_hours), unit="h")
    else:
        timestamps = dates
    valid = timestamps[timestamps.notna()]
    if not len(valid):
        return {"status": "FAIL", "invalid_dates": int(dates.isna().sum()),
                "invalid_timestamps": len(frame), "missing_timestamps": []}
    frequency = "h" if hourly else "D"
    grid = pd.date_range(valid.min(), valid.max(), freq=frequency)
    observed = pd.DatetimeIndex(valid.unique()).sort_values()
    missing = grid.difference(observed)
    result = {"status": "PASS" if timestamps.notna().all() else "FAIL",
        "first_timestamp": valid.min().isoformat(), "last_timestamp": valid.max().isoformat(),
        "invalid_dates": int(dates.isna().sum()), "invalid_timestamps": int(timestamps.isna().sum()),
        "chronological": bool(timestamps.notna().all() and valid.is_monotonic_increasing),
        "distinct_dates": int(dates.nunique()), "years": sorted(int(y) for y in dates.dt.year.unique() if pd.notna(y)),
        "leap_day_2012_present": bool(dates.eq(pd.Timestamp("2012-02-29")).any()),
        "observed_rows": len(frame), "unique_timestamps": len(observed),
        "duplicate_timestamps": int(valid.duplicated().sum()), "theoretical_slots": len(grid),
        "missing_count": len(missing), "missing_timestamps": [t.isoformat() for t in missing],
        "time_convention": "Heures locales naïves sans fuseau ni décalage UTC fourni ; aucune correction DST supposée."}
    if hourly:
        daily_counts = valid.dt.normalize().value_counts().sort_index()
        calendar = pd.date_range(valid.min().normalize(), valid.max().normalize(), freq="D")
        # Zéro ici signifie aucun timestamp observé pour ce jour dans le rapport,
        # jamais une imputation du nombre de locations.
        daily_counts = daily_counts.reindex(calendar, fill_value=0)
        complete = (valid.min() == pd.Timestamp("2011-01-01 00:00")
                    and valid.max() == pd.Timestamp("2012-12-31 23:00"))
        result.update(days_24=int(daily_counts.eq(24).sum()), days_under_24=int(daily_counts.lt(24).sum()),
            days_over_24=int(daily_counts.gt(24).sum()), calendar_days=len(calendar),
            day_counts=[{"dteday": str(date.date()), "observed_hours": int(count)} for date, count in daily_counts.items()],
            covers_full_2011_2012=bool(complete), full_period_expected_hours=17544 if complete else None,
            full_period_row_difference=17544-len(frame) if complete else None)
    return result


def compare_hourly_daily(hour: pd.DataFrame, day: pd.DataFrame) -> dict[str, Any]:
    """Comparer uniquement des sommes temporaires ; ne fusionner aucune source."""
    required = {"dteday", *COUNTERS}
    if not required.issubset(hour.columns) or not required.issubset(day.columns):
        return {"status": "NOT_RUN", "reason": "Colonnes nécessaires absentes"}
    if day.dteday.duplicated().any():
        return {"status": "NOT_RUN", "reason": "Dates journalières dupliquées"}
    views = []
    for frame in (hour, day):
        numeric = frame[COUNTERS].apply(pd.to_numeric, errors="coerce")
        if not np.isfinite(numeric.to_numpy(dtype=float, na_value=np.nan)).all() or parse_dates(frame.dteday).isna().any():
            return {"status": "NOT_RUN", "reason": "Dates ou compteurs invalides : agrégation non interprétable"}
        views.append(numeric.assign(dteday=frame.dteday.to_numpy()))
    sums = views[0].groupby("dteday")[COUNTERS].sum()
    reference = views[1].set_index("dteday")[COUNTERS]
    common = sums.index.intersection(reference.index)
    difference = sums.loc[common] - reference.loc[common]
    details = {}; all_differences = []
    for counter in COUNTERS:
        absolute = difference[counter].abs()
        details[counter] = {"identical_days": int(absolute.eq(0).sum()),
            "different_days": int(absolute.ne(0).sum()),
            "maximum_absolute_difference": absolute.max() if len(common) else None,
            "total_absolute_difference": absolute.sum()}
        for date in common[absolute.ne(0)]:
            all_differences.append({"dteday": str(date), "column": counter,
                "hourly_sum": sums.loc[date, counter], "daily_value": reference.loc[date, counter],
                "absolute_difference": absolute.loc[date]})
    equal_days = difference.eq(0).all(axis=1)
    only_hour = list(map(str, sums.index.difference(reference.index)))
    only_day = list(map(str, reference.index.difference(sums.index)))
    return {"status": "PASS" if equal_days.all() and not only_hour and not only_day else "WARNING",
        "common_dates": len(common), "dates_only_hour": only_hour, "dates_only_day": only_day,
        "all_counters_identical_days": int(equal_days.sum()),
        "all_counters_different_days": int((~equal_days).sum()), "counters": details,
        "differences": all_differences, "examples": all_differences[:10]}


def json_safe(value: Any) -> Any:
    """Convertir les scalaires scientifiques en valeurs JSON strictement valides."""
    if isinstance(value, dict):
        return {str(key): json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_safe(item) for item in value]
    if isinstance(value, np.generic):
        return json_safe(value.item())
    if value is None or value is pd.NA or value is pd.NaT:
        return None
    if isinstance(value, float) and not np.isfinite(value):
        return None if np.isnan(value) else "Infinity" if value > 0 else "-Infinity"
    if isinstance(value, (pd.Timestamp, datetime)):
        return value.isoformat()
    return value


def classify_findings(files: dict, comparison: dict) -> list[dict[str, Any]]:
    """Classifier les problèmes mesurés, en séparant données et documentation."""
    findings = []
    def add(file: str, column: str, count: int | None, severity: str, nature: str,
            impact: str, recommendation: str, kind: str = "data") -> None:
        findings.append({"file": file, "column_or_relation": column, "affected_observations": count,
            "severity": severity, "nature": nature, "potential_impact": impact,
            "recommendation": recommendation, "kind": kind})
    for name, report in files.items():
        if not report["column_order_matches"]:
            add(name, "structure", report["rows"], "ERROR", "Schéma ou ordre des colonnes divergent",
                "Chargement ambigu", "Décider du schéma sans modifier les sources.")
        for column, checks in report["missing"].items():
            if checks["missing_count"]:
                add(name, column, checks["missing_count"], "WARNING", "Valeurs manquantes détectées",
                    "Calculs futurs incomplets", "Définir ultérieurement une stratégie sans fuite.")
        for column, checks in report["domains"].items():
            if checks["out_of_domain_count"]:
                add(name, column, checks["out_of_domain_count"], "ERROR", "Valeurs hors domaine",
                    "Interprétation ou calcul invalide", "Examiner les exemples avant toute correction.")
        for key, checks in report["duplicates"].items():
            if checks.get("duplicate_count", 0):
                add(name, key, checks["involved_rows"], "ERROR", "Doublons détectés",
                    "Surpondération ou ambiguïté temporelle", "Décider du traitement sans supprimer automatiquement.")
        for key, checks in report["relations"].items():
            if isinstance(checks, dict) and checks.get("incorrect_count", 0):
                add(name, key, checks["incorrect_count"], "ERROR", "Relation logique ou calendrier incohérent",
                    "Cible ou calendrier à clarifier", "Examiner les exemples et la documentation.")
        temporal = report["temporal"]
        if temporal.get("missing_count", 0):
            add(name, "timestamps", None, "WARNING", f"{temporal['missing_count']} créneaux absents de la grille naïve",
                "Couverture temporelle irrégulière ; absence différente de zéro location",
                "Décider ultérieurement du traitement des lacunes, sans créer de lignes à cette étape.")
        if temporal.get("chronological") is False:
            add(name, "timestamps", report["rows"], "ERROR", "Ordre chronologique non conforme",
                "Séparation chronologique future à risque", "Clarifier les timestamps avant le protocole futur.")
    if comparison["status"] != "PASS":
        add("hour.csv / day.csv", "sommes journalières", comparison.get("all_counters_different_days"),
            "WARNING", "Comparaison journalière divergente ou non exécutable", "Références à examiner",
            "Ne pas désigner arbitrairement l'une des sources comme erronée.")
    add("Readme.txt / page UCI", "season", None, "WARNING", "Libellés officiels des saisons contradictoires",
        "Interprétation des codes ambiguë ; catégories numériques 1 à 4 valides",
        "Conserver les codes ; clarifier le dictionnaire avant interprétation.", "documentation")
    add("Readme.txt / page UCI", "temp / atemp", None, "WARNING", "Descriptions de normalisation différentes",
        "Conversion en températures physiques ambiguë",
        "Ne pas inverser arbitrairement une formule ; documenter la convention retenue ultérieurement.", "documentation")
    add("hour.csv", "fuseau horaire / DST", None, "WARNING", "Aucun fuseau ni décalage UTC par ligne",
        "Une grille naïve ne démontre pas des heures physiques manquantes liées au changement d'heure",
        "Garder les timestamps naïfs et clarifier toute politique de fuseau ultérieurement.", "limitation")
    add("hour.csv / day.csv", "casual + registered = cnt", None, "INFO", "Composantes de la cible : risque de fuite",
        "Entrées permettant de reconstruire directement la cible",
        "Respecter l'exclusion prévue par AGENTS ; aucune sélection définitive effectuée ici.", "constraint")
    add("page UCI / Readme.txt", "nombre d'instances", None, "INFO", "Page UCI : 17389 ; Readme et CSV : 17379 heures",
        "Confusion sur la taille attendue", "Utiliser les comptages réels ; ne pas ajuster les données.", "documentation")
    return findings


def audit_dataset(project_root: Path) -> dict[str, Any]:
    """Auditer les deux sources officielles après vérification de leur intégrité."""
    root = Path(project_root)
    before = verify_sources(root)
    files = {}; frames = {}
    for name, hourly in [("hour.csv", True), ("day.csv", False)]:
        frame, raw, layout = load_csv_readonly(root / "data/raw" / name)
        frames[name] = frame
        details = inspect_frame(frame, hourly, raw, layout)
        details["relations"] = check_relations(frame)
        details["temporal"] = inspect_temporal(frame, hourly)
        files[name] = details
    comparison = compare_hourly_daily(frames["hour.csv"], frames["day.csv"])
    findings = classify_findings(files, comparison)
    after = verify_sources(root)
    if before != after:
        raise ValueError("Sources modifiées pendant l'inspection")
    report = {"audited_at_utc": datetime.now(timezone.utc).isoformat(), "step": "1.2",
        "technical_status": "PASS", "data_quality_status": "utilisable avec réserves" if findings else "conforme",
        "source_integrity": {"status": "PASS", "before": before, "after": after, "identical": True},
        "files": files, "hourly_preview": {"first_five": frames["hour.csv"].head(5).to_dict(orient="records"),
            "last_five": frames["hour.csv"].tail(5).to_dict(orient="records")},
        "hourly_daily_comparison": comparison, "findings": findings,
        "severity_counts": {level: sum(item["severity"] == level for item in findings) for level in ["INFO", "WARNING", "ERROR", "CRITICAL"]},
        "documentation": {"url": DOCUMENTATION_URL, "local_readme": "data/raw/Readme.txt",
            "season_readme": "1=printemps, 2=été, 3=automne, 4=hiver",
            "season_uci_page": "1=hiver, 2=printemps, 3=été, 4=automne",
            "temperature_readme": "temp divisée par 41 ; atemp divisée par 50",
            "temperature_uci_page": "temp : (t-(-8))/(39-(-8)) ; atemp : (t-(-16))/(50-(-16)), échelle horaire",
            "normalized_check": "Bornes [0,1] ; aucune inversion de normalisation ni détection statistique des extrêmes."},
        "scope": "Diagnostic uniquement ; aucun EDA, nettoyage, imputation, séparation ou entraînement."}
    return json_safe(report)


def markdown_table(headers: list[str], rows: list[list[Any]]) -> str:
    """Créer un tableau sans dépendance optionnelle de rendu Markdown."""
    def cell(value: Any) -> str:
        return str(value).replace("|", "\\|").replace("\n", " ")
    return "\n".join(["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |",
                      *["| " + " | ".join(cell(v) for v in row) + " |" for row in rows]])


def render_markdown_report(report: dict) -> str:
    """Présenter tous les contrôles, y compris les tables par colonne, en français."""
    lines = ["# Rapport de qualité des données — étape 1.2", "",
        f"Audit UTC : {report['audited_at_utc']}", "", "## Résumé exécutif", "",
        f"Statut technique : **{report['technical_status']}**. Qualité : **{report['data_quality_status']}**.",
        "Sources brutes inchangées ; contrôles effectués en mémoire, aucune correction.", "",
        "## Intégrité des sources", "",
        markdown_table(["Fichier", "Octets", "SHA-256 avant", "SHA-256 après", "Statut"], [
            [name, item['size_bytes'], item['sha256'], report['source_integrity']['after'][name]['sha256'], "PASS"]
            for name, item in report['source_integrity']['before'].items()])]
    for name, details in report["files"].items():
        lines.extend(["", f"## {name}", "", f"{details['rows']} observations, {details['column_count']} colonnes.",
            f"Ordre des colonnes conforme : {details['column_order_matches']}.",
            f"Colonnes manquantes : {details['missing_columns']} ; supplémentaires : {details['extra_columns']}.",
            f"Colonnes vides : {details['entirely_empty_columns']} ; constantes : {details['constant_columns']}.",
            f"Disposition CSV : {json.dumps(details['csv_layout'], ensure_ascii=False)}", "", "### Types et domaines", "",
            markdown_table(["Colonne", "Type Pandas", "Type attendu", "Domaine", "Min", "Max", "Distinctes", "Hors domaine", "Non numériques", "Infinies", "Statut"], [
                [column, d['observed_dtype'], details['expected_types'][column], d['expected_domain'], d['minimum'], d['maximum'],
                 d['distinct_count'], d['out_of_domain_count'], d['nonnumeric_count'], d['infinite_count'], d['status']]
                for column, d in details['domains'].items()]), "", "### Valeurs manquantes et caractères", "",
            markdown_table(["Colonne", "NA", "%", "Non NA", "Vides", "Espaces seuls", "Marqueurs", "Zéros valides", "Espaces quelconques", "Caractères inattendus"], [
                [column, m['missing_count'], m['missing_percent'], m['non_missing_count'], m['empty_strings'], m['whitespace_only'],
                 m['textual_markers'], m['valid_zero_count'], details['characters'][column]['any_whitespace'],
                 details['characters'][column]['unexpected_field_characters']]
                for column, m in details['missing'].items()]), "", "### Doublons", "",
            markdown_table(["Contrôle", "Doublons après le premier", "Lignes impliquées", "Exemples"], [
                [key, d.get('duplicate_count'), d.get('involved_rows'), d.get('examples')] for key, d in details['duplicates'].items()]),
            "", "### Calendrier et relations", "", "```json", json.dumps(details['relations'],ensure_ascii=False,indent=2), "```",
            "", "### Couverture temporelle", "", "```json",
            json.dumps({key:value for key,value in details['temporal'].items() if key not in ['missing_timestamps','day_counts']},ensure_ascii=False,indent=2), "```"])
    for label, rows in report['hourly_preview'].items():
        lines.extend(["", "## " + ("Cinq premières observations horaires" if label=='first_five' else "Cinq dernières observations horaires"), "",
            markdown_table(HOUR_COLUMNS, [[row[c] for c in HOUR_COLUMNS] for row in rows])])
    lines.extend(["", "## Comparaison horaire / journalière", "", "```json",
        json.dumps(report['hourly_daily_comparison'],ensure_ascii=False,indent=2), "```", "", "## Problèmes et recommandations", "",
        markdown_table(["Fichier", "Colonne / relation", "Observations affectées", "Gravité", "Nature", "Impact", "Recommandation"], [
            [f['file'], f['column_or_relation'], f['affected_observations'], f['severity'], f['nature'], f['potential_impact'], f['recommendation']]
            for f in report['findings']]), "",
        "Une valeur null pour les observations affectées signifie une limitation documentaire ou des créneaux absents, sans observation existante à compter.",
        "Les valeurs extrêmes dans les bornes ne sont pas classées comme anomalies statistiques.", "",
        "## Conventions et limites", "", "```json", json.dumps(report['documentation'],ensure_ascii=False,indent=2), "```", "",
        "La convention weekday=0 dimanche est vérifiée contre les dates ; les descriptions officielles ne détaillent pas cet encodage.",
        "La grille horaire est naïve : pas de fuseau ni de décalage par ligne, aucune hypothèse de correction des changements d'heure.",
        "Les absences ne représentent pas nécessairement des zéros de location et ne sont pas imputées.",
        "La liste exacte est conservée dans [missing_hours.csv](missing_hours.csv) et dans le JSON.",
        "Aucune donnée n'est écrite dans data/processed. Les choix futurs attendent une validation.", ""])
    return "\n".join(lines)


def write_reports(report: dict, output_directory: Path) -> None:
    """Écrire uniquement les diagnostics JSON, Markdown et grille des absences."""
    output = Path(output_directory)
    output.mkdir(parents=True, exist_ok=True)
    sanitized = json_safe(report)
    serialized = json.dumps(sanitized, ensure_ascii=False, indent=2, allow_nan=False)
    (output / "data_quality_report.json").write_text(serialized + "\n", encoding="utf-8")
    (output / "data_quality_report.md").write_text(render_markdown_report(sanitized), encoding="utf-8")
    missing = sanitized['files']['hour.csv']['temporal']['missing_timestamps']
    with (output / "missing_hours.csv").open("w", encoding="utf-8", newline="") as target:
        writer = csv.writer(target)
        writer.writerow(["timestamp", "dteday", "hr"])
        for value in missing:
            timestamp = pd.Timestamp(value)
            writer.writerow([timestamp.strftime("%Y-%m-%d %H:%M:%S"), timestamp.strftime("%Y-%m-%d"), timestamp.hour])
