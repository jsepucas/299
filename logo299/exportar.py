"""Guarda las imágenes en disco."""

from pathlib import Path


def guardar_png(imagen, nombre, config):
    """Guarda la imagen en la carpeta de salida y devuelve su ruta."""
    carpeta = Path(config.carpeta_salida)
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta = carpeta / f"{nombre}.png"
    imagen.save(ruta)
    return ruta
