"""Mapa de luz -> brillo de cada celda."""

import numpy as np


def mapa_degradado(config):
    """Mapa de luz de prueba: de 0 a la izquierda a 1 a la derecha."""
    alto, ancho = config.forma_mapa
    return np.tile(np.linspace(0, 1, ancho), (alto, 1))


def brillo_por_celda(mapa, config):
    """Media de los píxeles del mapa que caen dentro de cada celda."""
    medidas = (config.ancho, config.alto, config.celda_ancho,
               config.celda_alto, config.margen_x, config.margen_y)
    if any(medida % config.q for medida in medidas):
        raise ValueError("Lienzo, celda y márgenes deben ser múltiplos de q")
    if mapa.shape != config.forma_mapa:
        raise ValueError(f"El mapa mide {mapa.shape} y debería medir {config.forma_mapa}")

    # Pasamos las medidas de píxeles de pantalla a píxeles del mapa.
    alto, ancho = config.celda_alto // config.q, config.celda_ancho // config.q
    y, x = config.margen_y // config.q, config.margen_x // config.q
    util = mapa[y:y + config.filas * alto, x:x + config.columnas * ancho]

    # Separamos cada celda en sus propios ejes (1 y 3) y hacemos la media en ellos.
    return util.reshape(config.filas, alto, config.columnas, ancho).mean(axis=(1, 3))
