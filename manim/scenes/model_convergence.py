"""Convergence scientifique : historiques enregistrés et métriques figées, sans fit."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
from manim import (Axes, VGroup, VMobject, Line, Create, FadeIn, FadeOut, ReplacementTransform,
                   LEFT, DOWN, UP, Circumscribe)
from common import BikeShareScene, label, metric_card, load_convergence_data, BLUE, TEAL, ORANGE, MUTED


class ModelConvergenceScene(BikeShareScene):
    def construct(self):
        data = load_convergence_data()
        variants = data['variants']
        self.opening('04', 'BikeShare model convergence', 'REAL TRAINING RECORDS  /  Exact recorded samples, no smoothing or retraining.')
        initial = label(f'Initial train MSE: {variants["V1"]["history"][0]:,.4f}', 24, MUTED).move_to([0, 1.78, 0])
        axes = Axes(x_range=[0, np.log10(20001), 1], y_range=[0, 50000, 10000],
                    x_length=7.3, y_length=3.55,
                    axis_config={'color': MUTED, 'include_ticks': False}, tips=False).move_to([-2.25, -.65, 0])
        ticks = VGroup()
        for iteration in [0, 10, 100, 1000, 10000]:
            point = axes.c2p(np.log10(iteration+1), 0)
            ticks.add(Line(point, point+DOWN*.07, color=MUTED),
                      label(f'{iteration:,}', 17, MUTED).move_to(point+DOWN*.25))
        for cost in [0, 10000, 30000, 50000]:
            ticks.add(label(f'{cost//1000}k', 17, MUTED).next_to(axes.c2p(0, cost), LEFT, buff=.14))
        xlabel = label('Iteration t · log10(t + 1) spacing', 19, MUTED).move_to([-2.25, -3.03, 0])
        ylabel = label('Train MSE', 19, MUTED).move_to([-5.5, 1.4, 0])
        legend = VGroup(label('V1', 19, BLUE), label('V2', 19, TEAL)).arrange([1, 0, 0], buff=.35).move_to([.3, 1.4, 0])
        self.play(FadeIn(initial), Create(axes), FadeIn(ticks), FadeIn(xlabel), FadeIn(ylabel), FadeIn(legend), run_time=3)
        curves = VGroup()
        for name, color in [('V1', BLUE), ('V2', TEAL)]:
            entry = variants[name]
            indices = entry['indices']
            points = [axes.c2p(np.log10(int(index)+1), entry['history'][index]) for index in indices]
            curves.add(VMobject(color=color, stroke_width=3).set_points_as_corners(points))
        self.play(*[Create(curve) for curve in curves], run_time=6)
        cards = VGroup(*[metric_card(name+' · FINAL TRAIN MSE', f'{variants[name]["history"][-1]:,.4f}',
            f'{variants[name]["iterations"]:,} updates · {variants[name]["features"]+1} parameters',
            [4.35, y, 0], width=4., height=1.35, color=color)
            for name, y, color in [('V1', .85, BLUE), ('V2', -.7, TEAL)]])
        self.play(FadeIn(cards), run_time=2)
        validation = metric_card('VALIDATION MAE · RAW', f'{variants["V1"]["validation_mae"]:.2f}  vs  {variants["V2"]["validation_mae"]:.2f}',
                                 'V1 → V2 selected before test', [4.35, -2.25, 0], width=4., height=1.35, color=ORANGE)
        self.play(FadeIn(validation), run_time=2)
        self.play(Circumscribe(cards[1], color=TEAL), run_time=1)
        self.wait(3)
        self.check_frame(initial, axes, ticks, xlabel, ylabel, legend, cards, validation)
        selected = label('V2 selected on validation BEFORE the final test', 25, TEAL).move_to([0, 1.78, 0])
        self.play(FadeOut(VGroup(axes, ticks, xlabel, ylabel, legend, curves, cards, validation)),
                  ReplacementTransform(initial, selected), run_time=1.5)
        test = data['test']
        metrics = VGroup(
            metric_card('TEST MAE · RAW', f'{test["raw"]["mae"]:.2f}', 'Rentals per hour · lower is better', [-4.35, .3, 0], color=BLUE),
            metric_card('TEST R² · RAW', f'{test["raw"]["r2"]:.3f}', 'Explained variation, not accuracy', [0, .3, 0], color=TEAL),
            metric_card('TEST MAE · CLIPPED', f'{test["non_negative"]["mae"]:.2f}', 'max(0, raw) · before rounding', [4.35, .3, 0], color=ORANGE))
        self.play(FadeIn(metrics), run_time=1.5)
        detail = VGroup(label('V2: 56 features + 1 bias = 57 parameters', 28, TEAL),
                        label('Hour indicators + hour × workingday interactions', 25, MUTED),
                        label('Richer inputs. Still linear in the coefficients.', 26)).arrange(DOWN, buff=.4).move_to([0, -2.0, 0])
        self.play(FadeIn(detail), run_time=1)
        self.check_frame(selected, metrics, detail)
        self.finish_at(30)
