# Rapport de qualité des données — étape 1.2

Audit UTC : 2026-12-16T00:05:42.699439+00:00

## Résumé exécutif

Statut technique : **PASS**. Qualité : **utilisable avec réserves**.
Sources brutes inchangées ; contrôles effectués en mémoire, aucune correction.

## Intégrité des sources

| Fichier | Octets | SHA-256 avant | SHA-256 après | Statut |
| --- | --- | --- | --- | --- |
| bike-sharing-dataset.zip | 279992 | b70182d0d0508e9abbb79306ce5c0cec34869000f8220175ac83d11dbe845401 | b70182d0d0508e9abbb79306ce5c0cec34869000f8220175ac83d11dbe845401 | PASS |
| hour.csv | 1156736 | e03de4ee4ef4dc376ac6e04bf829673c6269e8eba5c60fa121640fa2f829504f | e03de4ee4ef4dc376ac6e04bf829673c6269e8eba5c60fa121640fa2f829504f | PASS |
| day.csv | 57569 | a6bcf826782d3c0fbfdcbeead17cd0884185a0dafe8ff10cd48a874ee7ba18be | a6bcf826782d3c0fbfdcbeead17cd0884185a0dafe8ff10cd48a874ee7ba18be | PASS |
| Readme.txt | 5607 | b92c8628622948bf0828c43a1b315d1517c3d7fd63654730d0dea379b8e88175 | b92c8628622948bf0828c43a1b315d1517c3d7fd63654730d0dea379b8e88175 | PASS |
| dataset_metadata.json | 3251 | bc93dfb69b3df4159bc057baaa59d041fafc6ce50448b73c78b832a480f6ee25 | bc93dfb69b3df4159bc057baaa59d041fafc6ce50448b73c78b832a480f6ee25 | PASS |

## hour.csv

17379 observations, 17 colonnes.
Ordre des colonnes conforme : True.
Colonnes manquantes : [] ; supplémentaires : [].
Colonnes vides : [] ; constantes : [].
Disposition CSV : {"header": ["instant", "dteday", "season", "yr", "mnth", "hr", "holiday", "weekday", "workingday", "weathersit", "temp", "atemp", "hum", "windspeed", "casual", "registered", "cnt"], "records": 17379, "malformed_rows": [], "duplicate_columns": [], "unexpected_header_characters": []}

### Types et domaines

| Colonne | Type Pandas | Type attendu | Domaine | Min | Max | Distinctes | Hors domaine | Non numériques | Infinies | Statut |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| instant | int64 | entier | entier (identifiant) | 1 | 17379 | 17379 | 0 | 0 | 0 | PASS |
| dteday | str | date YYYY-MM-DD | date valide YYYY-MM-DD | 2011-01-01 | 2012-12-31 | 731 | 0 | 0 | 0 | PASS |
| season | int64 | entier | entier dans {1, 2, 3, 4} | 1 | 4 | 4 | 0 | 0 | 0 | PASS |
| yr | int64 | entier | entier dans {0, 1} | 0 | 1 | 2 | 0 | 0 | 0 | PASS |
| mnth | int64 | entier | entier dans {1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12} | 1 | 12 | 12 | 0 | 0 | 0 | PASS |
| hr | int64 | entier | entier dans {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23} | 0 | 23 | 24 | 0 | 0 | 0 | PASS |
| holiday | int64 | entier | entier dans {0, 1} | 0 | 1 | 2 | 0 | 0 | 0 | PASS |
| weekday | int64 | entier | entier dans {0, 1, 2, 3, 4, 5, 6} | 0 | 6 | 7 | 0 | 0 | 0 | PASS |
| workingday | int64 | entier | entier dans {0, 1} | 0 | 1 | 2 | 0 | 0 | 0 | PASS |
| weathersit | int64 | entier | entier dans {1, 2, 3, 4} | 1 | 4 | 4 | 0 | 0 | 0 | PASS |
| temp | float64 | réel normalisé | réel normalisé dans [0, 1] ; conventions physiques documentées séparément | 0.02 | 1.0 | 50 | 0 | 0 | 0 | PASS |
| atemp | float64 | réel normalisé | réel normalisé dans [0, 1] ; conventions physiques documentées séparément | 0.0 | 1.0 | 65 | 0 | 0 | 0 | PASS |
| hum | float64 | réel normalisé | réel normalisé dans [0, 1] ; conventions physiques documentées séparément | 0.0 | 1.0 | 89 | 0 | 0 | 0 | PASS |
| windspeed | float64 | réel normalisé | réel normalisé dans [0, 1] ; conventions physiques documentées séparément | 0.0 | 0.8507 | 30 | 0 | 0 | 0 | PASS |
| casual | int64 | entier | entier >= 0 | 0 | 367 | 322 | 0 | 0 | 0 | PASS |
| registered | int64 | entier | entier >= 0 | 0 | 886 | 776 | 0 | 0 | 0 | PASS |
| cnt | int64 | entier | entier >= 0 | 1 | 977 | 869 | 0 | 0 | 0 | PASS |

### Valeurs manquantes et caractères

| Colonne | NA | % | Non NA | Vides | Espaces seuls | Marqueurs | Zéros valides | Espaces quelconques | Caractères inattendus |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| instant | 0 | 0.0 | 17379 | 0 | 0 | 0 | 0 | 0 | 0 |
| dteday | 0 | 0.0 | 17379 | 0 | 0 | 0 | 0 | 0 | 0 |
| season | 0 | 0.0 | 17379 | 0 | 0 | 0 | 0 | 0 | 0 |
| yr | 0 | 0.0 | 17379 | 0 | 0 | 0 | 8645 | 0 | 0 |
| mnth | 0 | 0.0 | 17379 | 0 | 0 | 0 | 0 | 0 | 0 |
| hr | 0 | 0.0 | 17379 | 0 | 0 | 0 | 726 | 0 | 0 |
| holiday | 0 | 0.0 | 17379 | 0 | 0 | 0 | 16879 | 0 | 0 |
| weekday | 0 | 0.0 | 17379 | 0 | 0 | 0 | 2502 | 0 | 0 |
| workingday | 0 | 0.0 | 17379 | 0 | 0 | 0 | 5514 | 0 | 0 |
| weathersit | 0 | 0.0 | 17379 | 0 | 0 | 0 | 0 | 0 | 0 |
| temp | 0 | 0.0 | 17379 | 0 | 0 | 0 | 0 | 0 | 0 |
| atemp | 0 | 0.0 | 17379 | 0 | 0 | 0 | 2 | 0 | 0 |
| hum | 0 | 0.0 | 17379 | 0 | 0 | 0 | 22 | 0 | 0 |
| windspeed | 0 | 0.0 | 17379 | 0 | 0 | 0 | 2180 | 0 | 0 |
| casual | 0 | 0.0 | 17379 | 0 | 0 | 0 | 1581 | 0 | 0 |
| registered | 0 | 0.0 | 17379 | 0 | 0 | 0 | 24 | 0 | 0 |
| cnt | 0 | 0.0 | 17379 | 0 | 0 | 0 | 0 | 0 | 0 |

### Doublons

| Contrôle | Doublons après le premier | Lignes impliquées | Exemples |
| --- | --- | --- | --- |
| exact | 0 | 0 | [] |
| instant | 0 | 0 | [] |
| temporal | 0 | 0 | [] |

### Calendrier et relations

```json
{
  "cnt_sum": {
    "checked_rows": 17379,
    "correct_count": 17379,
    "incorrect_count": 0,
    "compliance_percent": 100.0,
    "examples": [],
    "status": "PASS"
  },
  "year": {
    "checked_rows": 17379,
    "correct_count": 17379,
    "incorrect_count": 0,
    "compliance_percent": 100.0,
    "examples": [],
    "status": "PASS"
  },
  "month": {
    "checked_rows": 17379,
    "correct_count": 17379,
    "incorrect_count": 0,
    "compliance_percent": 100.0,
    "examples": [],
    "status": "PASS"
  },
  "weekday": {
    "checked_rows": 17379,
    "correct_count": 17379,
    "incorrect_count": 0,
    "compliance_percent": 100.0,
    "examples": [],
    "status": "PASS"
  },
  "workingday": {
    "checked_rows": 17379,
    "correct_count": 17379,
    "incorrect_count": 0,
    "compliance_percent": 100.0,
    "examples": [],
    "status": "PASS"
  },
  "weekday_convention": "0=dimanche, 1=lundi, ..., 6=samedi ; vérifiée par comparaison aux dates",
  "monday_zero_mismatch_count": 17379
}
```

### Couverture temporelle

```json
{
  "status": "PASS",
  "first_timestamp": "2011-01-01T00:00:00",
  "last_timestamp": "2012-12-31T23:00:00",
  "invalid_dates": 0,
  "invalid_timestamps": 0,
  "chronological": true,
  "distinct_dates": 731,
  "years": [
    2011,
    2012
  ],
  "leap_day_2012_present": true,
  "observed_rows": 17379,
  "unique_timestamps": 17379,
  "duplicate_timestamps": 0,
  "theoretical_slots": 17544,
  "missing_count": 165,
  "time_convention": "Heures locales naïves sans fuseau ni décalage UTC fourni ; aucune correction DST supposée.",
  "days_24": 655,
  "days_under_24": 76,
  "days_over_24": 0,
  "calendar_days": 731,
  "covers_full_2011_2012": true,
  "full_period_expected_hours": 17544,
  "full_period_row_difference": 165
}
```

## day.csv

731 observations, 16 colonnes.
Ordre des colonnes conforme : True.
Colonnes manquantes : [] ; supplémentaires : [].
Colonnes vides : [] ; constantes : [].
Disposition CSV : {"header": ["instant", "dteday", "season", "yr", "mnth", "holiday", "weekday", "workingday", "weathersit", "temp", "atemp", "hum", "windspeed", "casual", "registered", "cnt"], "records": 731, "malformed_rows": [], "duplicate_columns": [], "unexpected_header_characters": []}

### Types et domaines

| Colonne | Type Pandas | Type attendu | Domaine | Min | Max | Distinctes | Hors domaine | Non numériques | Infinies | Statut |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| instant | int64 | entier | entier (identifiant) | 1 | 731 | 731 | 0 | 0 | 0 | PASS |
| dteday | str | date YYYY-MM-DD | date valide YYYY-MM-DD | 2011-01-01 | 2012-12-31 | 731 | 0 | 0 | 0 | PASS |
| season | int64 | entier | entier dans {1, 2, 3, 4} | 1 | 4 | 4 | 0 | 0 | 0 | PASS |
| yr | int64 | entier | entier dans {0, 1} | 0 | 1 | 2 | 0 | 0 | 0 | PASS |
| mnth | int64 | entier | entier dans {1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12} | 1 | 12 | 12 | 0 | 0 | 0 | PASS |
| holiday | int64 | entier | entier dans {0, 1} | 0 | 1 | 2 | 0 | 0 | 0 | PASS |
| weekday | int64 | entier | entier dans {0, 1, 2, 3, 4, 5, 6} | 0 | 6 | 7 | 0 | 0 | 0 | PASS |
| workingday | int64 | entier | entier dans {0, 1} | 0 | 1 | 2 | 0 | 0 | 0 | PASS |
| weathersit | int64 | entier | entier dans {1, 2, 3, 4} | 1 | 3 | 3 | 0 | 0 | 0 | PASS |
| temp | float64 | réel normalisé | réel normalisé dans [0, 1] ; conventions physiques documentées séparément | 0.0591304 | 0.861667 | 499 | 0 | 0 | 0 | PASS |
| atemp | float64 | réel normalisé | réel normalisé dans [0, 1] ; conventions physiques documentées séparément | 0.0790696 | 0.840896 | 690 | 0 | 0 | 0 | PASS |
| hum | float64 | réel normalisé | réel normalisé dans [0, 1] ; conventions physiques documentées séparément | 0.0 | 0.9725 | 595 | 0 | 0 | 0 | PASS |
| windspeed | float64 | réel normalisé | réel normalisé dans [0, 1] ; conventions physiques documentées séparément | 0.0223917 | 0.507463 | 650 | 0 | 0 | 0 | PASS |
| casual | int64 | entier | entier >= 0 | 2 | 3410 | 606 | 0 | 0 | 0 | PASS |
| registered | int64 | entier | entier >= 0 | 20 | 6946 | 679 | 0 | 0 | 0 | PASS |
| cnt | int64 | entier | entier >= 0 | 22 | 8714 | 696 | 0 | 0 | 0 | PASS |

### Valeurs manquantes et caractères

| Colonne | NA | % | Non NA | Vides | Espaces seuls | Marqueurs | Zéros valides | Espaces quelconques | Caractères inattendus |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| instant | 0 | 0.0 | 731 | 0 | 0 | 0 | 0 | 0 | 0 |
| dteday | 0 | 0.0 | 731 | 0 | 0 | 0 | 0 | 0 | 0 |
| season | 0 | 0.0 | 731 | 0 | 0 | 0 | 0 | 0 | 0 |
| yr | 0 | 0.0 | 731 | 0 | 0 | 0 | 365 | 0 | 0 |
| mnth | 0 | 0.0 | 731 | 0 | 0 | 0 | 0 | 0 | 0 |
| holiday | 0 | 0.0 | 731 | 0 | 0 | 0 | 710 | 0 | 0 |
| weekday | 0 | 0.0 | 731 | 0 | 0 | 0 | 105 | 0 | 0 |
| workingday | 0 | 0.0 | 731 | 0 | 0 | 0 | 231 | 0 | 0 |
| weathersit | 0 | 0.0 | 731 | 0 | 0 | 0 | 0 | 0 | 0 |
| temp | 0 | 0.0 | 731 | 0 | 0 | 0 | 0 | 0 | 0 |
| atemp | 0 | 0.0 | 731 | 0 | 0 | 0 | 0 | 0 | 0 |
| hum | 0 | 0.0 | 731 | 0 | 0 | 0 | 1 | 0 | 0 |
| windspeed | 0 | 0.0 | 731 | 0 | 0 | 0 | 0 | 0 | 0 |
| casual | 0 | 0.0 | 731 | 0 | 0 | 0 | 0 | 0 | 0 |
| registered | 0 | 0.0 | 731 | 0 | 0 | 0 | 0 | 0 | 0 |
| cnt | 0 | 0.0 | 731 | 0 | 0 | 0 | 0 | 0 | 0 |

### Doublons

| Contrôle | Doublons après le premier | Lignes impliquées | Exemples |
| --- | --- | --- | --- |
| exact | 0 | 0 | [] |
| instant | 0 | 0 | [] |
| temporal | 0 | 0 | [] |

### Calendrier et relations

```json
{
  "cnt_sum": {
    "checked_rows": 731,
    "correct_count": 731,
    "incorrect_count": 0,
    "compliance_percent": 100.0,
    "examples": [],
    "status": "PASS"
  },
  "year": {
    "checked_rows": 731,
    "correct_count": 731,
    "incorrect_count": 0,
    "compliance_percent": 100.0,
    "examples": [],
    "status": "PASS"
  },
  "month": {
    "checked_rows": 731,
    "correct_count": 731,
    "incorrect_count": 0,
    "compliance_percent": 100.0,
    "examples": [],
    "status": "PASS"
  },
  "weekday": {
    "checked_rows": 731,
    "correct_count": 731,
    "incorrect_count": 0,
    "compliance_percent": 100.0,
    "examples": [],
    "status": "PASS"
  },
  "workingday": {
    "checked_rows": 731,
    "correct_count": 731,
    "incorrect_count": 0,
    "compliance_percent": 100.0,
    "examples": [],
    "status": "PASS"
  },
  "weekday_convention": "0=dimanche, 1=lundi, ..., 6=samedi ; vérifiée par comparaison aux dates",
  "monday_zero_mismatch_count": 731
}
```

### Couverture temporelle

```json
{
  "status": "PASS",
  "first_timestamp": "2011-01-01T00:00:00",
  "last_timestamp": "2012-12-31T00:00:00",
  "invalid_dates": 0,
  "invalid_timestamps": 0,
  "chronological": true,
  "distinct_dates": 731,
  "years": [
    2011,
    2012
  ],
  "leap_day_2012_present": true,
  "observed_rows": 731,
  "unique_timestamps": 731,
  "duplicate_timestamps": 0,
  "theoretical_slots": 731,
  "missing_count": 0,
  "time_convention": "Heures locales naïves sans fuseau ni décalage UTC fourni ; aucune correction DST supposée."
}
```

## Cinq premières observations horaires

| instant | dteday | season | yr | mnth | hr | holiday | weekday | workingday | weathersit | temp | atemp | hum | windspeed | casual | registered | cnt |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2011-01-01 | 1 | 0 | 1 | 0 | 0 | 6 | 0 | 1 | 0.24 | 0.2879 | 0.81 | 0.0 | 3 | 13 | 16 |
| 2 | 2011-01-01 | 1 | 0 | 1 | 1 | 0 | 6 | 0 | 1 | 0.22 | 0.2727 | 0.8 | 0.0 | 8 | 32 | 40 |
| 3 | 2011-01-01 | 1 | 0 | 1 | 2 | 0 | 6 | 0 | 1 | 0.22 | 0.2727 | 0.8 | 0.0 | 5 | 27 | 32 |
| 4 | 2011-01-01 | 1 | 0 | 1 | 3 | 0 | 6 | 0 | 1 | 0.24 | 0.2879 | 0.75 | 0.0 | 3 | 10 | 13 |
| 5 | 2011-01-01 | 1 | 0 | 1 | 4 | 0 | 6 | 0 | 1 | 0.24 | 0.2879 | 0.75 | 0.0 | 0 | 1 | 1 |

## Cinq dernières observations horaires

| instant | dteday | season | yr | mnth | hr | holiday | weekday | workingday | weathersit | temp | atemp | hum | windspeed | casual | registered | cnt |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 17375 | 2012-12-31 | 1 | 1 | 12 | 19 | 0 | 1 | 1 | 2 | 0.26 | 0.2576 | 0.6 | 0.1642 | 11 | 108 | 119 |
| 17376 | 2012-12-31 | 1 | 1 | 12 | 20 | 0 | 1 | 1 | 2 | 0.26 | 0.2576 | 0.6 | 0.1642 | 8 | 81 | 89 |
| 17377 | 2012-12-31 | 1 | 1 | 12 | 21 | 0 | 1 | 1 | 1 | 0.26 | 0.2576 | 0.6 | 0.1642 | 7 | 83 | 90 |
| 17378 | 2012-12-31 | 1 | 1 | 12 | 22 | 0 | 1 | 1 | 1 | 0.26 | 0.2727 | 0.56 | 0.1343 | 13 | 48 | 61 |
| 17379 | 2012-12-31 | 1 | 1 | 12 | 23 | 0 | 1 | 1 | 1 | 0.26 | 0.2727 | 0.65 | 0.1343 | 12 | 37 | 49 |

## Comparaison horaire / journalière

```json
{
  "status": "PASS",
  "common_dates": 731,
  "dates_only_hour": [],
  "dates_only_day": [],
  "all_counters_identical_days": 731,
  "all_counters_different_days": 0,
  "counters": {
    "casual": {
      "identical_days": 731,
      "different_days": 0,
      "maximum_absolute_difference": 0,
      "total_absolute_difference": 0
    },
    "registered": {
      "identical_days": 731,
      "different_days": 0,
      "maximum_absolute_difference": 0,
      "total_absolute_difference": 0
    },
    "cnt": {
      "identical_days": 731,
      "different_days": 0,
      "maximum_absolute_difference": 0,
      "total_absolute_difference": 0
    }
  },
  "differences": [],
  "examples": []
}
```

## Problèmes et recommandations

| Fichier | Colonne / relation | Observations affectées | Gravité | Nature | Impact | Recommandation |
| --- | --- | --- | --- | --- | --- | --- |
| hour.csv | timestamps | None | WARNING | 165 créneaux absents de la grille naïve | Couverture temporelle irrégulière ; absence différente de zéro location | Décider ultérieurement du traitement des lacunes, sans créer de lignes à cette étape. |
| Readme.txt / page UCI | season | None | WARNING | Libellés officiels des saisons contradictoires | Interprétation des codes ambiguë ; catégories numériques 1 à 4 valides | Conserver les codes ; clarifier le dictionnaire avant interprétation. |
| Readme.txt / page UCI | temp / atemp | None | WARNING | Descriptions de normalisation différentes | Conversion en températures physiques ambiguë | Ne pas inverser arbitrairement une formule ; documenter la convention retenue ultérieurement. |
| hour.csv | fuseau horaire / DST | None | WARNING | Aucun fuseau ni décalage UTC par ligne | Une grille naïve ne démontre pas des heures physiques manquantes liées au changement d'heure | Garder les timestamps naïfs et clarifier toute politique de fuseau ultérieurement. |
| hour.csv / day.csv | casual + registered = cnt | None | INFO | Composantes de la cible : risque de fuite | Entrées permettant de reconstruire directement la cible | Respecter l'exclusion prévue par AGENTS ; aucune sélection définitive effectuée ici. |
| page UCI / Readme.txt | nombre d'instances | None | INFO | Page UCI : 17389 ; Readme et CSV : 17379 heures | Confusion sur la taille attendue | Utiliser les comptages réels ; ne pas ajuster les données. |

Une valeur null pour les observations affectées signifie une limitation documentaire ou des créneaux absents, sans observation existante à compter.
Les valeurs extrêmes dans les bornes ne sont pas classées comme anomalies statistiques.

## Conventions et limites

```json
{
  "url": "https://archive.ics.uci.edu/dataset/275/bike-sharing-dataset",
  "local_readme": "data/raw/Readme.txt",
  "season_readme": "1=printemps, 2=été, 3=automne, 4=hiver",
  "season_uci_page": "1=hiver, 2=printemps, 3=été, 4=automne",
  "temperature_readme": "temp divisée par 41 ; atemp divisée par 50",
  "temperature_uci_page": "temp : (t-(-8))/(39-(-8)) ; atemp : (t-(-16))/(50-(-16)), échelle horaire",
  "normalized_check": "Bornes [0,1] ; aucune inversion de normalisation ni détection statistique des extrêmes."
}
```

La convention weekday=0 dimanche est vérifiée contre les dates ; les descriptions officielles ne détaillent pas cet encodage.
La grille horaire est naïve : pas de fuseau ni de décalage par ligne, aucune hypothèse de correction des changements d'heure.
Les absences ne représentent pas nécessairement des zéros de location et ne sont pas imputées.
La liste exacte est conservée dans [missing_hours.csv](missing_hours.csv) et dans le JSON.
Aucune donnée n'est écrite dans data/processed. Les choix futurs attendent une validation.

## Validation d'exécution de cette étape

Le script a été exécuté réellement depuis la racine et depuis `.venv` : code 0
dans les deux cas. Les cinq fichiers bruts ont aussi été comparés aux octets
sauvegardés avant inspection. Les 146 versions applicatives et pip sont inchangés,
comme les requirements, les 39 tests précédents et les 21 règles permanentes.
Aucun fichier indexé, commit ou dépôt distant. Aucun nettoyage des données.

Commandes exécutées (répertoires temporaires dédiés à cette validation) :

```powershell
.\.venv\Scripts\python.exe scripts/inspect_dataset.py
.\.venv\Scripts\python.exe -m pytest tests -v --basetemp=.venv/.step12-validation/full-tests-tmp -o cache_dir=.venv/.step12-validation/full-tests-cache
.\.venv\Scripts\python.exe -m pip check
git check-attr text -- data/raw/hour.csv data/raw/day.csv data/raw/Readme.txt data/raw/bike-sharing-dataset.zip
```

Les 32 tests unitaires ont d'abord réussi avec 18 avertissements concernant
`dayofweek`. L'API non dépréciée `day_of_week` a été utilisée ; la suite complète
a ensuite réussi sans avertissement. Git a refusé le contrôle depuis le contexte
hors bac à sable utilisé pour MiKTeX (propriétaire différent). Le contrôle a réussi
dans le contexte propriétaire, sans exception `safe.directory`, modification des
droits ou changement global.

Sortie complète de pytest :

```text
============================= test session starts =============================
platform win32 -- Python 3.13.15, pytest-9.2.0, pluggy-1.7.0 -- .\.venv\Scripts\python.exe
cachedir: .venv\.step12-validation\full-tests-cache
rootdir: .
plugins: anyio-4.16.0, platformdirs-4.14.9
collecting ... collected 71 items

tests/test_data_inspection.py::test_conforming_dataset PASSED            [  1%]
tests/test_data_inspection.py::test_required_column_missing PASSED       [  2%]
tests/test_data_inspection.py::test_invalid_numeric_type PASSED          [  4%]
tests/test_data_inspection.py::test_missing_value PASSED                 [  5%]
tests/test_data_inspection.py::test_infinite_value PASSED                [  7%]
tests/test_data_inspection.py::test_exact_duplicate PASSED               [  8%]
tests/test_data_inspection.py::test_duplicate_identifier PASSED          [  9%]
tests/test_data_inspection.py::test_duplicate_timestamp PASSED           [ 11%]
tests/test_data_inspection.py::test_hour_outside_domain PASSED           [ 12%]
tests/test_data_inspection.py::test_invalid_category PASSED              [ 14%]
tests/test_data_inspection.py::test_negative_counter PASSED              [ 15%]
tests/test_data_inspection.py::test_invalid_date PASSED                  [ 16%]
tests/test_data_inspection.py::test_missing_hour PASSED                  [ 18%]
tests/test_data_inspection.py::test_duplicate_does_not_hide_gap PASSED   [ 19%]
tests/test_data_inspection.py::test_incorrect_count_relation PASSED      [ 21%]
tests/test_data_inspection.py::test_incorrect_workingday PASSED          [ 22%]
tests/test_data_inspection.py::test_calendar_relationship[yr-1-year] PASSED [ 23%]
tests/test_data_inspection.py::test_calendar_relationship[mnth-2-month] PASSED [ 25%]
tests/test_data_inspection.py::test_calendar_relationship[weekday-2-weekday] PASSED [ 26%]
tests/test_data_inspection.py::test_weekday_convention_sunday_zero PASSED [ 28%]
tests/test_data_inspection.py::test_daily_aggregation_matches PASSED     [ 29%]
tests/test_data_inspection.py::test_daily_aggregation_differs PASSED     [ 30%]
tests/test_data_inspection.py::test_dates_only_in_one_file PASSED        [ 32%]
tests/test_data_inspection.py::test_input_frames_preserved PASSED        [ 33%]
tests/test_data_inspection.py::test_csv_readonly_and_textual_missing PASSED [ 35%]
tests/test_data_inspection.py::test_malformed_csv_detected PASSED        [ 36%]
tests/test_data_inspection.py::test_duplicate_csv_columns_detected PASSED [ 38%]
tests/test_data_inspection.py::test_noninteger_counter PASSED            [ 39%]
tests/test_data_inspection.py::test_missing_calendar_day_reported PASSED [ 40%]
tests/test_data_inspection.py::test_valid_json_reports_and_missing_csv PASSED [ 42%]
tests/test_data_inspection.py::test_nonfinite_json_serialization PASSED  [ 43%]
tests/test_data_inspection.py::test_integrity_mismatch_stops_inspection PASSED [ 45%]
tests/test_download_dataset.py::test_valid_zip PASSED                    [ 46%]
tests/test_download_dataset.py::test_sha256_known_bytes PASSED           [ 47%]
tests/test_download_dataset.py::test_invalid_archive PASSED              [ 49%]
tests/test_download_dataset.py::test_only_authorized_files_extracted PASSED [ 50%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[../outside.txt] PASSED [ 52%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[/absolute.txt] PASSED [ 53%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[C:/outside.txt] PASSED [ 54%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[..\\outside.txt] PASSED [ 56%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[\\\\server\\share\\file] PASSED [ 57%]
tests/test_download_dataset.py::test_missing_file_rejected PASSED        [ 59%]
tests/test_download_dataset.py::test_original_bytes_preserved PASSED     [ 60%]
tests/test_download_dataset.py::test_preexisting_different_file_preserved PASSED [ 61%]
tests/test_download_dataset.py::test_crc_corruption_rejected PASSED      [ 63%]
tests/test_download_dataset.py::test_second_execution_does_not_download PASSED [ 64%]
tests/test_environment.py::test_direct_dependency_import[numpy] PASSED   [ 66%]
tests/test_environment.py::test_direct_dependency_import[pandas] PASSED  [ 67%]
tests/test_environment.py::test_direct_dependency_import[matplotlib] PASSED [ 69%]
tests/test_environment.py::test_direct_dependency_import[seaborn] PASSED [ 70%]
tests/test_environment.py::test_direct_dependency_import[sklearn] PASSED [ 71%]
tests/test_environment.py::test_direct_dependency_import[jupyterlab] PASSED [ 73%]
tests/test_environment.py::test_direct_dependency_import[ipykernel] PASSED [ 74%]
tests/test_environment.py::test_direct_dependency_import[nbconvert] PASSED [ 76%]
tests/test_environment.py::test_direct_dependency_import[streamlit] PASSED [ 77%]
tests/test_environment.py::test_direct_dependency_import[plotly] PASSED  [ 78%]
tests/test_environment.py::test_direct_dependency_import[pytest] PASSED  [ 80%]
tests/test_environment.py::test_numpy_vector_addition PASSED             [ 81%]
tests/test_environment.py::test_pandas_mean PASSED                       [ 83%]
tests/test_environment.py::test_mean_absolute_error PASSED               [ 84%]
tests/test_environment.py::test_plotly_json_serialization PASSED         [ 85%]
tests/test_manim_environment.py::test_manim_import_origin PASSED         [ 87%]
tests/test_manim_environment.py::test_manim_classes_available[Scene] PASSED [ 88%]
tests/test_manim_environment.py::test_manim_classes_available[MathTex] PASSED [ 90%]
tests/test_manim_environment.py::test_manim_classes_available[Axes] PASSED [ 91%]
tests/test_manim_environment.py::test_manim_classes_available[Dot] PASSED [ 92%]
tests/test_manim_environment.py::test_circle_creation PASSED             [ 94%]
tests/test_manim_environment.py::test_cairo_and_pango_components PASSED  [ 95%]
tests/test_manim_environment.py::test_video_components PASSED            [ 97%]
tests/test_manim_environment.py::test_latex_executable_available[latex] PASSED [ 98%]
tests/test_manim_environment.py::test_latex_executable_available[dvisvgm] PASSED [100%]

============================= 71 passed in 5.04s ==============================
```

Sortie complète de pip check :

```text
No broken requirements found.
```

Attributs Git réellement observés :

```text
data/raw/hour.csv: text: unset
data/raw/day.csv: text: unset
data/raw/Readme.txt: text: unset
data/raw/bike-sharing-dataset.zip: text: unset
```

`core.autocrlf=true`, lu dans la configuration système Git, reste inchangé.
Les quatre règles ciblées `-text` empêchent la conversion des octets des sources
originales ; aucun fichier n'a été ajouté à l'index.
