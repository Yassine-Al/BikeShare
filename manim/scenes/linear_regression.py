"""Droite synthétique, pente/intercept, puis régression multiple et matrice."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
from manim import (Axes, Dot, VGroup, Line, DashedLine, Create, FadeIn, FadeOut,
                   Write, ReplacementTransform, LaggedStart, UP, DOWN, RIGHT)
from common import BikeShareScene, label, formula, BLUE, TEAL, ORANGE, MUTED


class LinearRegressionScene(BikeShareScene):
    def construct(self):
        self.opening('01', 'Linear regression', 'SYNTHETIC EXAMPLE  /  An illustrative line, not the trained BikeShare model.')
        axes = Axes(x_range=[0, 5, 1], y_range=[0, 6, 1], x_length=5.8, y_length=3.9,
            axis_config={'color': MUTED, 'include_numbers': True, 'font_size': 19}, tips=False).move_to([-3.15, -.45, 0])
        points = np.array([[.6, 1.5], [1.4, 2.], [2.2, 3.3], [3.1, 3.5], [4.2, 4.9]])
        dots = VGroup(*[Dot(axes.c2p(x, y), radius=.065, color=BLUE) for x, y in points])
        axis_labels = VGroup(label('x', 22).next_to(axes.x_axis, RIGHT), label('y', 22).next_to(axes.y_axis, UP))
        line = axes.plot(lambda x: .9*x+1, x_range=[0, 5], color=TEAL)
        self.play(Create(axes), FadeIn(axis_labels), LaggedStart(*[FadeIn(dot) for dot in dots], lag_ratio=.12), run_time=2)
        self.play(Create(line), run_time=1.5)
        self.wait(.5)
        slope = VGroup(DashedLine(axes.c2p(1, 1.9), axes.c2p(3, 1.9), color=ORANGE),
                       Line(axes.c2p(3, 1.9), axes.c2p(3, 3.7), color=ORANGE))
        slope_formula = formula(r'w=\frac{\Delta\hat y}{\Delta x}=0.9', color=ORANGE, max_width=5).move_to([3.4, .75, 0])
        self.play(Create(slope), Write(slope_formula), run_time=1.5)
        self.wait(1)
        intercept = Dot(axes.c2p(0, 1), color=ORANGE, radius=.095)
        intercept_label = formula('b=1', color=ORANGE).move_to([3.4, -.35, 0])
        self.play(FadeIn(intercept), Write(intercept_label), run_time=1)
        self.wait(1)
        simple = formula(r'\hat y=wx+b', size=48, color=TEAL).move_to([3.4, -1.75, 0])
        self.play(Write(simple), run_time=1)
        self.check_frame(axes, axis_labels, slope_formula, intercept_label, simple)
        self.wait(2)
        multiple = formula(r'\hat y_i=w_1x_{i1}+w_2x_{i2}+\cdots+w_nx_{in}+b', size=42).move_to([0, 1.05, 0])
        self.play(FadeOut(VGroup(axes, axis_labels, dots, line, slope, slope_formula, intercept, intercept_label)),
                  ReplacementTransform(simple, multiple), run_time=1.5)
        inputs = label('Hour  /  Weather  /  Season  /  Working day', 28, BLUE).move_to([0, -.05, 0])
        encoded = label('7 source inputs  →  56 encoded features in V2', 23, MUTED).move_to([0, -.65, 0])
        self.play(FadeIn(inputs), FadeIn(encoded), run_time=1)
        self.wait(2)
        matrix = formula(r'\hat{\mathbf y}=X\mathbf w+b\mathbf 1', size=48, color=TEAL).move_to([0, -1.65, 0])
        self.play(Write(matrix), run_time=1)
        dimensions = label('X: m × n     w: n weights     b: one shared bias', 23, MUTED).move_to([0, -2.65, 0])
        self.play(FadeIn(dimensions), run_time=.8)
        self.check_frame(multiple, inputs, encoded, matrix, dimensions)
        self.finish_at(20)
