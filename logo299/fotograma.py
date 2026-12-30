"""Une todos los pasos: de un ángulo a una imagen terminada."""

from functools import lru_cache

import numpy as np

from logo299.dibujo import dibujar, resplandor
from logo299.escena import mapa_de_luz
from logo299.geometria import crear_tubo
from logo299.halo import anadir_halo
from logo299.rejilla import brillo_por_celda

# El tubo no depende del ángulo: se calcula una vez y se guarda.
_tubo = lru_cache(maxsize=1)(crear_tubo)


def crear_fotograma(angulo, config):
    """La imagen terminada del logo girado ese ángulo, en grados."""
    angulo = angulo % 360
    puntos, normales = _tubo(config)
    # Dos subidas y bajadas por vuelta: acaba donde empezó y el bucle cierra.
    altura = config.balanceo * np.sin(np.radians(2 * angulo))
    mapa, silueta = mapa_de_luz(puntos - [0, altura, 0], normales, angulo, config)
    brillo = brillo_por_celda(anadir_halo(mapa, silueta, config), config)
    return resplandor(dibujar(brillo, config), config)


def angulos_del_giro(config):
    """Una vuelta sin repetir el final: 360 grados sería otra vez el fotograma 0."""
    return [360 * i / config.fotogramas for i in range(config.fotogramas)]


def crear_giro(config):
    """Va entregando los fotogramas de uno en uno, para no llenar la memoria."""
    for angulo in angulos_del_giro(config):
        yield crear_fotograma(angulo, config)
