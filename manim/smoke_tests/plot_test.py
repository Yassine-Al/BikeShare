"""Graphique illustratif de validation, sur observations explicitement fictives."""

from manim import (
    BLUE, DOWN, GRAY_B, RIGHT, UP, YELLOW,
    Axes, Create, Dot, FadeIn, FadeOut, Line, Scene, Text, VGroup,
)


class RegressionPlotTest(Scene):
    """Illustrer une droite et des résidus fixés, sans entraînement ni dataset."""

    def construct(self):
        axes = Axes(
            x_range=[0, 6, 1],
            y_range=[0, 6, 1],
            x_length=7.8,
            y_length=4.4,
            tips=False,
            axis_config={"include_numbers": False, "color": GRAY_B},
        )
        caption = Text(
            "Données fictives - aucun modèle entraîné", font_size=28
        ).to_edge(UP, buff=0.4)
        axis_labels = VGroup(
            Text("x", font_size=24).next_to(axes.x_axis.get_end(), RIGHT, buff=0.2),
            Text("y", font_size=24).next_to(axes.y_axis.get_end(), UP, buff=0.2),
        )
        # Les points et la droite sont fixés uniquement pour vérifier le rendu.
        fictitious_points = [(1, 1.2), (2, 2.8), (3, 2.2), (4, 3.9), (5, 3.5)]
        dots = VGroup(*(Dot(axes.c2p(x, y), radius=0.07) for x, y in fictitious_points))
        illustrative_line = Line(axes.c2p(0, 1), axes.c2p(6, 4.6), color=BLUE)
        line_label = Text(
            "Droite illustrative : y = 0,6x + 1", font_size=25
        ).to_edge(DOWN, buff=0.4)
        residuals = VGroup(*(
            Line(axes.c2p(x, y), axes.c2p(x, 0.6 * x + 1), color=YELLOW)
            for x, y in fictitious_points[::2]
        ))

        self.play(Create(axes), FadeIn(caption), FadeIn(axis_labels), run_time=1)
        self.play(FadeIn(dots), run_time=1)
        self.play(Create(illustrative_line), FadeIn(line_label), run_time=1)
        self.play(Create(residuals), run_time=1)
        self.wait(2)
        self.play(*(
            FadeOut(element)
            for element in (
                axes, caption, axis_labels, dots,
                illustrative_line, line_label, residuals,
            )
        ), run_time=1)
