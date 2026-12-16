"""Exécuter l'EDA de train depuis tout répertoire, sans modèle ni preprocessing."""
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
from src.eda import run_eda


def main() -> int:
    try:
        report = run_eda(PROJECT_ROOT)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f'EDA interrompue : {error}', file=sys.stderr)
        return 1
    for name, partition in report['split']['partitions'].items():
        print(f'{name}: {partition["start_date"]} -> {partition["end_date"]}, '
              f'n={partition["observations"]}, {partition["fraction"]:.4%}')
    print(f'EDA train uniquement : {len(report["figures"])} figures ; aucun modèle entraîné.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
