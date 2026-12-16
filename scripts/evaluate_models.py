"""Évaluer les modèles verrouillés et produire les figures, sans entraînement."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.evaluation import make_figures, run_evaluation

if __name__ == '__main__':
    result = run_evaluation(ROOT)
    figures = make_figures(ROOT)
    print('Évaluation finale :', result['status'], '; modèle maintenu :', result['selected_model_before_test'])
    print(len(figures), 'figures ; relance sans réentraînement ni nouvelle campagne.')
