"""Une todos los pasos: de un ángulo a una imagen terminada."""

from functools import lru_cache

from logo299.dibujo import dibujar, resplandor
from logo299.escena import mapa_de_luz
from logo299.geometria import crear_tubo
from logo299.halo import anadir_halo
from logo299.rejilla import brillo_por_celda

# El tubo no depende del ángulo: se calcula una vez y se guarda.
_tubo = lru_cache(maxsize=1)(crear_tubo)


def crear_fotograma(angulo, config):
    mapa, silueta = mapa_de_luz(*_tubo(config), angulo, config)
    brillo = brillo_por_celda(anadir_halo(mapa, silueta, config), config)
    return resplandor(dibujar(brillo, config), config)
