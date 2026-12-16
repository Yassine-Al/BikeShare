"""Smoke test géométrique uniquement, sans animation académique définitive."""

from manim import BLUE, TEAL, Circle, Create, FadeIn, FadeOut, Scene, Square, Text, Transform, UP


class GeometryTest(Scene):
    """Valider Cairo, le texte Pango et l'encodage d'une courte animation."""

    def construct(self):
        circle = Circle(radius=1, color=BLUE).shift(0.5 * UP)
        square = Square(side_length=2, color=TEAL).move_to(circle)
        caption = Text("Validation géométrique", font_size=32).move_to([0, -1.6, 0])

        self.play(Create(circle), run_time=1)
        self.play(Transform(circle, square), run_time=1)
        self.play(FadeIn(caption), run_time=1)
        self.wait(1)
        self.play(FadeOut(circle), FadeOut(caption), run_time=1)
