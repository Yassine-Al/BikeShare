"""Erreurs et carrés à échelle isotrope ; coût calculé sur les points affichés."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
from manim import (Axes, Dot, VGroup, DashedLine, Square, ValueTracker, DecimalNumber,
                   Create, FadeIn, Write, TransformFromCopy, always_redraw, RIGHT, DOWN)
from common import (BikeShareScene, label, formula, example_mse, SYNTHETIC_X, SYNTHETIC_Y,
                    INITIAL_LINE, FINAL_LINE, BLUE, TEAL, ORANGE, MUTED)


class MeanSquaredErrorScene(BikeShareScene):
    def construct(self):
        self.opening('02', 'Mean squared error', 'SYNTHETIC EXAMPLE  /  Three observed targets, three predictions, one measured cost.')
        axes = Axes(x_range=[0, 4, 1], y_range=[0, 4, 1], x_length=4.25, y_length=4.25,
            axis_config={'color': MUTED, 'include_numbers': True, 'font_size': 19}, tips=False).move_to([-3.6, -.35, 0])
        observed = VGroup(*[Dot(axes.c2p(x, y), color=BLUE, radius=.075) for x, y in zip(SYNTHETIC_X, SYNTHETIC_Y)])
        weight, bias = ValueTracker(INITIAL_LINE[0]), ValueTracker(INITIAL_LINE[1])

        def prediction(x):
            return weight.get_value()*x+bias.get_value()

        curve = always_redraw(lambda: axes.plot(prediction, x_range=[0, 3.7], color=TEAL))
        predicted = always_redraw(lambda: VGroup(*[Dot(axes.c2p(x, prediction(x)), color=TEAL, radius=.055) for x in SYNTHETIC_X]))

        def residuals():
            group = VGroup()
            for x, y in zip(SYNTHETIC_X, SYNTHETIC_Y):
                error = prediction(x)-y
                line = DashedLine(axes.c2p(x, y), axes.c2p(x, prediction(x) if abs(error) > 1e-8 else y+.0001), color=ORANGE)
                line.set_opacity(1 if abs(error) > 1e-8 else 0)
                group.add(line)
            return group

        segments = always_redraw(residuals)
        self.play(Create(axes), FadeIn(observed), run_time=1.5)
        legend = VGroup(label('Observed y', 18, BLUE), label('Predicted y-hat', 18, TEAL)
                        ).arrange(RIGHT, buff=.35).move_to([-3.6, -2.95, 0])
        self.play(Create(curve), FadeIn(predicted), FadeIn(legend), run_time=1.5)
        self.play(Create(segments), run_time=1.5)
        error_formula = formula(r'e_i=\hat y_i-y_i', color=ORANGE).move_to([3.15, 1.65, 0])
        self.play(Write(error_formula), run_time=1)
        centers = [[.65, 0, 0], [3.05, 0, 0], [5.45, 0, 0]]
        unit = np.linalg.norm(axes.c2p(0, 1)-axes.c2p(0, 0))

        def squares():
            group = VGroup()
            for index, (x, y) in enumerate(zip(SYNTHETIC_X, SYNTHETIC_Y)):
                side = abs(prediction(x)-y)*unit
                square = Square(side_length=max(side, .001), color=ORANGE, fill_opacity=.2, stroke_width=2)
                square.move_to(centers[index])
                if side <= 1e-8:
                    square.set_opacity(0)
                group.add(square)
            return group

        boxes = always_redraw(squares)
        values = VGroup(*[DecimalNumber((prediction(x)-y)**2, num_decimal_places=2, font_size=25, color=ORANGE)
                         .move_to(centers[i]) for i, (x, y) in enumerate(zip(SYNTHETIC_X, SYNTHETIC_Y))])
        for i, number in enumerate(values):
            number.add_updater(lambda mob, index=i: mob.set_value((prediction(SYNTHETIC_X[index])-SYNTHETIC_Y[index])**2)
                               .move_to(centers[index]))
        square_labels = VGroup(*[label(f'error {i+1} squared', 16, MUTED).move_to([center[0], -1.35, 0])
                               for i, center in enumerate(centers)])
        self.play(TransformFromCopy(segments, boxes), run_time=2)
        self.play(FadeIn(values), FadeIn(square_labels), run_time=.5)
        mse = formula(r'J(w,b)=\frac{1}{m}\sum_{i=1}^m(\hat y_i-y_i)^2', size=31, max_width=6.2).move_to([3.05, -1.95, 0])
        self.play(Write(mse), run_time=1.3)
        cost_number = DecimalNumber(example_mse(*INITIAL_LINE), num_decimal_places=4, font_size=37, color=TEAL).move_to([3.8, -2.65, 0])
        cost_number.add_updater(lambda mob: mob.set_value(example_mse(weight.get_value(), bias.get_value())))
        cost_name = label('MSE =', 25, TEAL).move_to([1.7, -2.65, 0])
        self.play(FadeIn(cost_name), FadeIn(cost_number), run_time=1)
        self.wait(2)
        self.play(weight.animate.set_value(FINAL_LINE[0]), bias.animate.set_value(FINAL_LINE[1]), run_time=4)
        note = VGroup(label('Larger errors receive a larger penalty.', 17, MUTED, 6.2),
                      label('MSE convention: no factor 1/2.', 17, MUTED, 6.2)).arrange(DOWN, buff=.09).move_to([3.05, -3.18, 0])
        self.play(FadeIn(note), run_time=1)
        self.check_frame(axes, error_formula, boxes, square_labels, mse, cost_name, cost_number, note)
        self.finish_at(25)
