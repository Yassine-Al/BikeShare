"""Préparer V1 et V2 sans recalculer les frontières ni entraîner de modèle."""
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
from src.preprocessing import prepare_data, preprocessing_report


def main() -> int:
    try:
        summary = prepare_data(PROJECT_ROOT)
        summary['generated_at_utc'] = datetime.now(timezone.utc).isoformat()
        (PROJECT_ROOT / 'reports/preprocessing_summary.json').write_text(
            json.dumps(summary, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')
        (PROJECT_ROOT / 'reports/preprocessing_report.md').write_text(preprocessing_report(summary), encoding='utf-8')
        for variant, representation in summary['manifest']['representations'].items():
            print(variant, ':', representation['n_features'], 'features transformées ; fit train uniquement')
        for name, details in summary['manifest']['partitions'].items():
            print(name, ':', details['observations'], 'observations alignées X/y/contexte')
        for alert in summary['warnings']:
            print('WARNING', alert['variant'], ':', alert['message'])
        return 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f'Préparation interrompue : {error}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
