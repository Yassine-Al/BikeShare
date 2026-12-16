"""Tests rapides de Manim ; les trois rendus complets sont lancés séparément."""

import importlib
from pathlib import Path
import shutil
import sys

import pytest


def test_manim_import_origin():
    """Vérifier que le dossier local manim/ ne masque pas le paquet installé."""
    import manim

    site_packages = (Path(sys.prefix) / "Lib/site-packages").resolve()
    assert Path(manim.__file__).resolve().is_relative_to(site_packages)


@pytest.mark.parametrize("class_name", ["Scene", "MathTex", "Axes", "Dot"])
def test_manim_classes_available(class_name):
    """Les classes utilisées dans les futurs exemples doivent être disponibles."""
    manim = importlib.import_module("manim")
    assert isinstance(getattr(manim, class_name), type)


def test_circle_creation():
    """Créer une géométrie simple sans lancer de rendu vidéo."""
    from manim import Circle

    circle = Circle(radius=1)
    assert circle.width == pytest.approx(2)
    assert circle.height == pytest.approx(2)


def test_cairo_and_pango_components():
    """Exercer les composants natifs Cairo et Pango sur de petits objets."""
    import cairo
    from manim import Text

    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 8, 8)
    assert surface.get_width() == 8
    text = Text("Validation", font_size=24)
    assert text.width > 0


def test_video_components():
    """Vérifier les codecs PyAV utilisés pour produire et lire les MP4."""
    import av

    assert av.Codec("libx264", "w").is_encoder
    assert av.Codec("h264", "r").is_decoder


@pytest.mark.parametrize("executable_name", ["latex", "dvisvgm"])
def test_latex_executable_available(executable_name):
    """Un outil LaTeX manquant est un échec explicite, jamais un succès simulé."""
    assert shutil.which(executable_name), (
        f"Environnement Manim incomplet : {executable_name} introuvable. "
        "Configurer une distribution LaTeX et son PATH de processus ; "
        "voir docs/manim_setup.md."
    )
