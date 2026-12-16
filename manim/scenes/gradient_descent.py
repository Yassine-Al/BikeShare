"""Gradients batch exacts et trajectoires calculées d'une quadratique scalaire."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from manim import (Axes, Dot, VGroup, ValueTracker, Line, Create, FadeIn, FadeOut, Write,
                   ReplacementTransform, Circumscribe, always_redraw)
from common import BikeShareScene, label, formula, quadratic_descent, BLUE, TEAL, ORANGE, MUTED


class GradientDescentScene(BikeShareScene):
    def construct(self):
        self.opening('03', 'Gradient descent', 'Exact batch gradients on the left. A one-parameter teaching example on the right.')
        residual = formula(r'\mathbf e=X\mathbf w+b\mathbf1-\mathbf y', size=34, max_width=6).move_to([-3.6, 1.3, 0])
        dw = formula(r'dw=\frac{2}{m}X^T\mathbf e', size=35, color=BLUE).move_to([-3.6, .3, 0])
        db = formula(r'db=\frac{2}{m}\sum_{i=1}^{m}e_i', size=35, color=BLUE).move_to([-3.6, -.65, 0])
        updates = VGroup(formula(r'\mathbf w\leftarrow\mathbf w-\alpha\,dw', size=34, color=TEAL),
                         formula(r'b\leftarrow b-\alpha\,db', size=34, color=TEAL)).arrange([0, -1, 0], buff=.25).move_to([-3.6, -1.8, 0])
        self.play(Write(residual), run_time=1.5)
        self.wait(1)
        self.play(Write(dw), Write(db), run_time=1.8)
        self.wait(1.2)
        self.play(Write(updates), run_time=1.5)
        self.wait(1)
        simultaneous = label('Same state → simultaneous update', 19, MUTED, 6).move_to([-3.6, -2.9, 0])
        self.play(FadeIn(simultaneous), run_time=.8)
        self.wait(1.2)
        axes = Axes(x_range=[-3, 3, 1], y_range=[0, 10, 5], x_length=5.25, y_length=3.3,
            axis_config={'color': MUTED, 'include_numbers': True, 'font_size': 18}, tips=False).move_to([3.55, -.3, 0])
        curve = axes.plot(lambda theta: theta**2, x_range=[-3, 3], color=BLUE)
        self.play(Create(axes), Create(curve), run_time=1.5)
        toy_formula = formula(r'J_s(\theta)=\theta^2,\quad g=2\theta', size=29, max_width=5.7).move_to([3.4, 1.7, 0])
        rate = formula(r'\alpha=0.25', size=30, color=TEAL).move_to([3.5, -2.4, 0])
        theta = ValueTracker(2.)
        moving = always_redraw(lambda: Dot(axes.c2p(theta.get_value(), theta.get_value()**2), color=TEAL, radius=.085))
        self.play(Write(toy_formula), FadeIn(rate), FadeIn(moving), run_time=1)
        good_positions = quadratic_descent()
        good_marks = VGroup(Dot(axes.c2p(2, 4), color=TEAL, radius=.045))
        self.add(good_marks)
        for value in good_positions[1:]:
            self.play(theta.animate.set_value(float(value)), run_time=.8)
            mark = Dot(axes.c2p(value, value**2), color=TEAL, radius=.04)
            good_marks.add(mark)
            self.add(mark)
        self.wait(1.1)
        self.play(Circumscribe(Dot(axes.c2p(0, 0), radius=.12, color=TEAL), color=TEAL), run_time=1)
        bridge = label('Same principle, 57 parameters in V2.', 21, MUTED, 6).move_to([3.4, -3.05, 0])
        self.play(FadeIn(bridge), run_time=.8)
        self.wait(1.2)
        bad_rate = formula(r'\alpha=1.1', size=30, color=ORANGE).move_to(rate)
        bad_theta = ValueTracker(2.)
        bad_dot = always_redraw(lambda: Dot(axes.c2p(bad_theta.get_value(), bad_theta.get_value()**2), color=ORANGE, radius=.085))
        self.play(ReplacementTransform(rate, bad_rate), FadeIn(bad_dot), moving.animate.set_opacity(.35), run_time=1)
        bad_positions = quadratic_descent(learning_rate=1.1, steps=2)
        bad_marks = VGroup()
        for previous, value in zip(bad_positions[:-1], bad_positions[1:]):
            path = Line(axes.c2p(previous, previous**2), axes.c2p(value, value**2), color=ORANGE, stroke_opacity=.35)
            self.play(bad_theta.animate.set_value(float(value)), Create(path), run_time=1.5)
            bad_marks.add(path)
        warning = label('Too large: cost 4 → 5.76 → 8.29', 20, ORANGE, 6).move_to(bridge)
        self.play(ReplacementTransform(bridge, warning), run_time=.8)
        self.check_frame(residual, dw, db, updates, simultaneous, axes, toy_formula, bad_rate, warning)
        self.finish_at(35)
