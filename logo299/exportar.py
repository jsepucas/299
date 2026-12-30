"""Guarda imágenes, vídeos y GIF en disco."""

import shutil
import tempfile
from pathlib import Path

import imageio_ffmpeg
from PIL import Image


def _guardar_entero(ruta, escribir):
    """Escribe en la carpeta temporal del sistema y mueve el archivo al terminar.

    Si algo falla a medias, no queda un archivo roto ni se pierde el que hubiera.
    """
    with tempfile.TemporaryDirectory() as carpeta:
        temporal = Path(carpeta) / ruta.name
        escribir(temporal)
        ruta.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(temporal, ruta)


def guardar_png(imagen, ruta):
    _guardar_entero(ruta, imagen.save)


def guardar_mp4(fotogramas, ruta, config):
    """Vídeo H.264, compatible con QuickTime."""
    def escribir(temporal):
        video = imageio_ffmpeg.write_frames(
            str(temporal), (config.ancho, config.alto), fps=config.fps, codec="libx264",
            quality=None, macro_block_size=2,
            output_params=["-crf", str(config.calidad_video), "-movflags", "+faststart"])
        video.send(None)  # arranca ffmpeg
        try:
            for imagen in fotogramas:
                video.send(imagen.tobytes())
        finally:
            video.close()

    _guardar_entero(ruta, escribir)


def guardar_gif(fotogramas, ruta, config):
    """GIF en bucle. Todos los fotogramas comparten los colores del primero."""
    def escribir(temporal):
        primero, *resto = fotogramas
        colores = primero.quantize(256)
        imagenes = [imagen.quantize(palette=colores, dither=Image.Dither.NONE)
                    for imagen in (primero, *resto)]
        imagenes[0].save(temporal, save_all=True, append_images=imagenes[1:],
                         duration=round(1000 / config.fps), loop=0)

    _guardar_entero(ruta, escribir)
