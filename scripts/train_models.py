"""Entraîner et verrouiller les modèles, sans charger les cibles test."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.training import run_training

if __name__ == '__main__':
    result = run_training(ROOT)
    print('Sélection verrouillée :', result['selected_model'], '; test non chargé.')
