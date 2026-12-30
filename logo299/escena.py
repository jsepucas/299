"""Tubo + ángulo -> mapa de luz visto desde la cámara."""

import numpy as np


def girar(vectores, angulo):
    """Giro sobre el eje vertical (Y), en grados."""
    a = np.radians(angulo % 360)
    x, y, z = vectores.T
    return np.stack([x * np.cos(a) + z * np.sin(a), y, z * np.cos(a) - x * np.sin(a)], axis=1)


def iluminar(normales, config):
    """Brillo de cada punto según cuánto mira su superficie hacia la luz."""
    luz = np.array(config.luz)
    d = normales @ (luz / np.linalg.norm(luz))
    frente, espalda = np.maximum(d, 0), np.maximum(-d, 0)
    brillo = (config.luz_ambiente + config.luz_difusa * frente
              + config.luz_brillo * frente ** config.exponente_brillo
              + config.luz_contraria * espalda)
    return np.clip(brillo, 0, 1)


def mapa_de_luz(puntos, normales, angulo, config):
    """Devuelve (mapa de brillo, silueta). Fuera de la silueta el brillo es 0."""
    puntos, normales = girar(puntos, angulo), girar(normales, angulo)
    x, y, z = puntos.T

    # Perspectiva: lo que está más cerca de la cámara se ve más grande.
    aumento = config.distancia_camara / (config.distancia_camara - z) * config.escala
    columna = np.floor((config.ancho / 2 + x * aumento) / config.q).astype(int)
    fila = np.floor((config.alto / 2 + y * aumento) / config.q).astype(int)

    alto, ancho = config.forma_mapa
    if columna.min() < 0 or fila.min() < 0 or columna.max() >= ancho or fila.max() >= alto:
        raise ValueError("El logo se sale de la imagen: baja la escala, el radio o el balanceo")

    # Pintamos de lejos a cerca: en cada píxel queda el punto más cercano.
    orden = np.argsort(z, kind="stable")
    fila, columna = fila[orden], columna[orden]
    mapa = np.zeros(config.forma_mapa)
    silueta = np.zeros(config.forma_mapa, dtype=bool)
    mapa[fila, columna] = iluminar(normales, config)[orden]
    silueta[fila, columna] = True
    return mapa, silueta
