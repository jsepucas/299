"""Brillo de cada celda -> carácter, color e imagen."""

import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFont


def indices_caracter(brillo, config):
    """Posición en la lista de caracteres que toca a cada celda."""
    total = len(config.caracteres)
    indices = (brillo ** config.exponente_caracter * total).astype(int)
    indices = np.minimum(indices, total - 1)
    return np.where(brillo < config.brillo_minimo, 0, indices)


def colores(brillo, config):
    """Color RGB de cada celda, interpolando entre los puntos de la paleta."""
    puntos = [punto for punto, _ in config.paleta]
    rgb = np.array([ImageColor.getrgb(color) for _, color in config.paleta])
    canales = [np.interp(brillo, puntos, rgb[:, canal]) for canal in range(3)]
    return np.stack(canales, axis=-1).round().astype(int)


def dibujar(brillo, config):
    """Dibuja la rejilla de caracteres a resolución nativa."""
    normal = ImageFont.truetype(config.fuente, config.fuente_tamano, index=config.indice_normal)
    negrita = ImageFont.truetype(config.fuente, config.fuente_tamano, index=config.indice_negrita)

    imagen = Image.new("RGB", (config.ancho, config.alto), config.paleta[0][1])
    lapiz = ImageDraw.Draw(imagen)
    indices = indices_caracter(brillo, config)
    rgb = colores(brillo, config)

    for fila, columna in np.argwhere(indices > 0).tolist():
        x = config.margen_x + columna * config.celda_ancho
        y = config.margen_y + fila * config.celda_alto
        fuente = negrita if brillo[fila, columna] >= config.brillo_negrita else normal
        lapiz.text((x, y), config.caracteres[indices[fila, columna]],
                   fill=tuple(rgb[fila, columna].tolist()), font=fuente)
    return imagen
