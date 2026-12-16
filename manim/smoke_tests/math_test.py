"""Smoke test MathTex : compiler trois formules, sans développer le modèle."""

from manim import FadeOut, MathTex, ReplacementTransform, Scene, Write, config


class MathFormulaTest(Scene):
    """Vérifier LaTeX, dvisvgm et le cadrage des formules demandées."""

    def construct(self):
        linear_formula = MathTex(r"\hat{y} = w x + b", font_size=48)
        cost_formula = MathTex(
            r"J(w,b)=\frac{1}{m}\sum_{i=1}^{m}(\hat{y}_i-y_i)^2",
            font_size=48,
        )
        gradient_formula = MathTex(
            r"w \leftarrow w-\alpha\frac{\partial J}{\partial w}",
            font_size=48,
        )

        for formula in (linear_formula, cost_formula, gradient_formula):
            formula.move_to([0, 0, 0])
            assert formula.width < config.frame_width - 0.8
            assert formula.height < config.frame_height - 0.8

        self.play(Write(linear_formula), run_time=1)
        self.wait(1)
        self.play(ReplacementTransform(linear_formula, cost_formula), run_time=1)
        self.wait(1)
        self.play(ReplacementTransform(cost_formula, gradient_formula), run_time=1)
        self.wait(2)
        self.play(FadeOut(gradient_formula), run_time=1)
