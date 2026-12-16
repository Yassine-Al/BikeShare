"""Identité commune, calculs illustratifs vérifiables et lecture des historiques figés."""
from pathlib import Path
import sys

import numpy as np
from manim import (Scene, Text, MathTex, VGroup, RoundedRectangle, Line, WHITE,
                   LEFT, RIGHT, UP, DOWN, config)

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

BACKGROUND, BLUE, TEAL, ORANGE, MUTED = '#0B1220', '#60A5FA', '#2DD4BF', '#FB923C', '#94A3B8'
SYNTHETIC_X = np.array([1., 2., 3.])
SYNTHETIC_Y = np.array([1., 3.5, 2.5])
INITIAL_LINE = (.5, .5)
FINAL_LINE = (.75, .75)


def example_mse(weight, bias):
    errors = weight*SYNTHETIC_X+bias-SYNTHETIC_Y
    return float(np.mean(errors**2))


def quadratic_descent(initial=2., learning_rate=.25, steps=7):
    """J_s(theta)=theta² ; conserver l'état initial et chaque mise à jour exacte."""
    if not np.isfinite(initial) or not np.isfinite(learning_rate) or learning_rate <= 0:
        raise ValueError('Paramètres scalaires finis et taux positif requis')
    if isinstance(steps, bool) or not isinstance(steps, int) or steps < 0:
        raise ValueError('Nombre entier de mises à jour positif ou nul requis')
    positions = [float(initial)]
    for _ in range(steps):
        positions.append(positions[-1]-learning_rate*2*positions[-1])
    return np.array(positions)


def history_indices(length, max_points=450):
    """Sous-échantillonnage exact des indices, dense au début ; aucun lissage."""
    if length < 2 or max_points < 2:
        raise ValueError('Au moins deux points requis')
    if length <= max_points:
        return np.arange(length, dtype=np.int64)
    return np.unique(np.r_[0, np.geomspace(1, length-1, max_points-2).astype(np.int64), length-1])


def load_convergence_data():
    """Vérifier les empreintes et l'identité entre rapport sélectionné et modèle."""
    from scripts.validate_data_dictionary import strict_json_load
    from src.training import load_selection, verify_hash
    from src.linear_regression import LinearRegressionScratch
    registry = strict_json_load(ROOT/'models/trained/model_registry.json')
    selection = load_selection(ROOT)
    training = strict_json_load(verify_hash(ROOT, registry['training_summary']))
    evaluation = strict_json_load(verify_hash(ROOT, registry['evaluation_summary']))
    variants = {}
    for name in ['V1', 'V2']:
        entry = training['variants'][name]
        trial = entry['trials'][entry['selected_trial_index']]
        model = LinearRegressionScratch.load(verify_hash(ROOT, selection['models'][name]['artifact']))
        history = np.asarray(trial['loss_history'], dtype=float)
        if (not np.array_equal(history, model.loss_history_) or len(history) != model.n_iter_+1
                or history[0] != trial['initial_cost'] or history[-1] != trial['final_cost']
                or model.n_iter_ != trial['iterations']):
            raise ValueError('Historique réel incohérent ; aucun graphique de remplacement')
        indices = history_indices(len(history))
        variants[name] = {'history': history, 'indices': indices, 'iterations': model.n_iter_,
                          'features': model.n_features_in_,
                          'validation_mae': training['comparisons'][name]['validation']['raw']['mae']}
    if selection['selected_model'] != 'V2':
        raise ValueError('La sélection validée doit rester V2')
    return {'variants': variants, 'test': evaluation['comparisons']['V2']}


def label(value, size=24, color=WHITE, max_width=None):
    text = Text(value, font='Arial', font_size=size, color=color)
    if max_width is not None and text.width > max_width:
        text.scale_to_fit_width(max_width)
    return text


def formula(value, size=38, color=WHITE, max_width=12):
    text = MathTex(value, font_size=size, color=color)
    if text.width > max_width:
        text.scale_to_fit_width(max_width)
    return text


def metric_card(title, value, detail, center, width=4., height=1.45, color=TEAL):
    box = RoundedRectangle(width=width, height=height, corner_radius=.15,
        stroke_color=color, stroke_width=1, fill_color='#111E32', fill_opacity=1).move_to(center)
    heading = label(title, 17, MUTED, width-.4).move_to(box.get_top()+DOWN*.27)
    number = label(value, 31, color, width-.4).move_to(box.get_center()+UP*.04)
    note = label(detail, 16, MUTED, width-.35).move_to(box.get_bottom()+UP*.23)
    return VGroup(box, heading, number, note)


class BikeShareScene(Scene):
    """En-tête, pied et marges partagés, sans configuration globale modifiée."""

    def opening(self, number, title, subtitle):
        self.camera.background_color = BACKGROUND
        self.add(label('BIKESHARE DEMAND AI  /  '+number, 17, TEAL).to_corner(UP+LEFT, buff=.5))
        self.add(label(title, 36).move_to([-6.25, 2.98, 0], aligned_edge=LEFT))
        self.add(label(subtitle, 19, MUTED, 12.4).move_to([-6.25, 2.43, 0], aligned_edge=LEFT))
        self.add(Line([-6.25, 2.12, 0], [6.25, 2.12, 0], stroke_color='#24334B'))
        self.add(label('NUMPY FROM SCRATCH', 15, MUTED).move_to([-6.25, -3.58, 0], aligned_edge=LEFT))
        self.add(label(number+' / 04', 15, MUTED).move_to([6.25, -3.58, 0], aligned_edge=RIGHT))

    def check_frame(self, *objects):
        """Contrôler les boîtes des éléments principaux aux états clés."""
        for item in objects:
            if (item.get_left()[0] < -config.frame_width/2+.12
                    or item.get_right()[0] > config.frame_width/2-.12
                    or item.get_bottom()[1] < -config.frame_height/2+.12
                    or item.get_top()[1] > config.frame_height/2-.12):
                raise ValueError('Élément hors cadre : '+type(item).__name__)

    def finish_at(self, duration):
        remaining = duration-self.time
        if remaining < -.01:
            raise ValueError(f'Durée de scène dépassée : {self.time:.3f} > {duration}')
        if remaining > 0:
            # Manim tronque les frames d'un wait statique : neutraliser l'erreur
            # flottante cumulée qui pourrait supprimer la dernière image.
            frames = round(remaining*config.frame_rate)
            if frames > 0:
                self.wait(frames/config.frame_rate+1e-8)
