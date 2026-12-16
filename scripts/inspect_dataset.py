"""Lancer l'audit de qualité depuis n'importe quel répertoire, sans écriture brute."""

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
# Le lancement direct d'un script ajoute scripts/, pas la racine, à sys.path.
sys.path.insert(0, str(PROJECT_ROOT))

from src.data_inspection import audit_dataset, markdown_table, write_reports


def main() -> int:
    """Renvoyer un échec pour une erreur technique, pas pour une réserve documentée."""
    try:
        report = audit_dataset(PROJECT_ROOT)
        write_reports(report, PROJECT_ROOT / "reports")
    except (OSError, ValueError, KeyError, StopIteration) as error:
        print(f"Audit interrompu : {error}", file=sys.stderr)
        return 1
    print(f"Audit technique : {report['technical_status']} ; qualité : {report['data_quality_status']}")
    for name, details in report['files'].items():
        temporal = details['temporal']
        print(f"{name} : {details['rows']} x {details['column_count']} ; "
              f"NA={sum(m['missing_count'] for m in details['missing'].values())} ; "
              f"heures/jours absents={temporal.get('missing_count')}")
    for label, rows in report['hourly_preview'].items():
        print("\n" + ("Cinq premières observations" if label=='first_five' else "Cinq dernières observations"))
        columns = list(rows[0])
        print(markdown_table(columns, [[row[c] for c in columns] for row in rows]))
    print(f"Niveaux des constats : {report['severity_counts']}")
    print("Rapports : reports/data_quality_report.json, reports/data_quality_report.md, reports/missing_hours.csv")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
