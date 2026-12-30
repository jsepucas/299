"""Brillo de cada celda -> carácter, color e imagen."""

import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFilter, ImageFont


def variacion_fija(forma, config):
    """Pequeño cambio por celda. Con la misma semilla sale siempre igual."""
    azar = np.random.default_rng(config.semilla)
    return azar.uniform(-config.variacion, config.variacion, forma)


def indices_caracter(brillo, config):
    """Posición en la lista de caracteres que toca a cada celda."""
    total = len(config.caracteres)
    variado = np.clip(brillo + variacion_fija(brillo.shape, config), 0, 1)
    indices = (variado ** config.exponente_caracter * total).astype(int)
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


def resplandor(imagen, config):
    """Suma una copia desenfocada, sin contar el color de fondo."""
    fondo = np.array(ImageColor.getrgb(config.paleta[0][1]))
    borrosa = imagen.filter(ImageFilter.GaussianBlur(config.resplandor_radio))
    luz = np.maximum(np.asarray(borrosa) - fondo, 0) * config.resplandor_fuerza
    return Image.fromarray(np.clip(np.asarray(imagen) + luz, 0, 255).round().astype(np.uint8))
