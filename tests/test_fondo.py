"""Tests de la luz, el halo y el fondo completo."""

import numpy as np
import pytest
from scipy.ndimage import binary_closing

from logo299.config import Config
from logo299.escena import mapa_de_luz
from logo299.fotograma import crear_fotograma
from logo299.geometria import crear_tubo
from logo299.halo import anadir_halo

CONFIG = Config()


@pytest.fixture(scope="module")
def tubo():
    return crear_tubo(CONFIG)


@pytest.mark.parametrize("angulo", [0, 60, 90])
def test_menos_del_uno_por_ciento_de_huecos(tubo, angulo):
    _, silueta = mapa_de_luz(*tubo, angulo, CONFIG)
    cerrada = binary_closing(silueta, iterations=3)
    assert (cerrada & ~silueta).sum() / cerrada.sum() < 0.01


def test_el_logo_cabe_en_todos_los_angulos(tubo):
    for angulo in range(0, 360, 10):
        mapa_de_luz(*tubo, angulo, CONFIG)  # da error si se sale


def test_el_halo_nunca_brilla_mas_que_el_cuerpo(tubo):
    mapa, silueta = mapa_de_luz(*tubo, 0, CONFIG)
    completo = anadir_halo(mapa, silueta, CONFIG)
    assert completo[~silueta].max() < completo[silueta].min()


def test_fondo_medidas_y_repetible():
    una, otra = crear_fotograma(0, CONFIG), crear_fotograma(360, CONFIG)
    assert una.size == (3024, 1964)
    assert np.array_equal(np.asarray(una), np.asarray(otra))
