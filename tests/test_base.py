"""Tests de la fase 1: rejilla, caracteres, colores e imagen."""

from dataclasses import replace

import numpy as np
import pytest
from PIL import ImageColor

from logo299.config import Config
from logo299.dibujo import colores, dibujar, indices_caracter
from logo299.exportar import guardar_png
from logo299.rejilla import brillo_por_celda, mapa_degradado

CONFIG = Config()


def test_medidas_de_la_rejilla():
    assert (CONFIG.columnas, CONFIG.filas) == (378, 140)
    assert (CONFIG.margen_x, CONFIG.margen_y) == (0, 2)
    assert CONFIG.forma_mapa == (982, 1512)


def test_brillo_es_la_media_de_su_celda():
    mapa = np.zeros(CONFIG.forma_mapa)
    # Celda de fila 1 y columna 2: 7x4 píxeles de mapa, con 1 de margen arriba.
    mapa[8:15, 8:10] = 1  # encendemos solo su mitad izquierda
    brillo = brillo_por_celda(mapa, CONFIG)
    assert brillo[1, 2] == pytest.approx(0.5)
    assert brillo.sum() == pytest.approx(0.5)  # ninguna otra celda se enciende


def test_celda_que_no_es_multiplo_de_q():
    config = replace(CONFIG, celda_ancho=9)
    with pytest.raises(ValueError):
        brillo_por_celda(mapa_degradado(config), config)


def test_caracteres_en_los_extremos():
    ultimo = len(CONFIG.caracteres) - 1
    brillo = np.array([0, 0.029, 1])
    assert indices_caracter(brillo, replace(CONFIG, variacion=0)).tolist() == [0, 0, ultimo]


def test_colores_exactos_en_los_puntos_de_la_paleta():
    puntos = np.array([punto for punto, _ in CONFIG.paleta])
    esperado = [list(ImageColor.getrgb(color)) for _, color in CONFIG.paleta]
    assert colores(puntos, CONFIG).tolist() == esperado


def test_png_medidas_y_repetible(tmp_path):
    config = replace(CONFIG, carpeta_salida=str(tmp_path))
    brillo = brillo_por_celda(mapa_degradado(config), config)
    una = guardar_png(dibujar(brillo, config), "una", config)
    otra = guardar_png(dibujar(brillo, config), "otra", config)
    assert una.read_bytes() == otra.read_bytes()
    # El ancho y el alto de un PNG están en los bytes 16 a 24 del archivo.
    datos = una.read_bytes()
    assert int.from_bytes(datos[16:20]) == 3024
    assert int.from_bytes(datos[20:24]) == 1964
