"""Tests de la animación."""

from dataclasses import replace

import imageio_ffmpeg
import numpy as np
from PIL import Image

from logo299.config import CONFIG_GIF, Config
from logo299.exportar import guardar_gif, guardar_mp4
from logo299.fotograma import angulos_del_giro, crear_fotograma, crear_giro


def test_la_vuelta_no_repite_el_primer_fotograma():
    angulos = angulos_del_giro(Config())
    assert len(angulos) == 180
    assert angulos[0] == 0 and angulos[-1] == 358


def test_el_balanceo_cierra_el_bucle():
    config = replace(CONFIG_GIF, balanceo=10)
    inicio, final = crear_fotograma(0, config), crear_fotograma(360, config)
    assert np.array_equal(np.asarray(inicio), np.asarray(final))
    assert crear_fotograma(45, config) != crear_fotograma(45, CONFIG_GIF)


def test_video_y_gif_guardan_todos_los_fotogramas(tmp_path):
    config = replace(CONFIG_GIF, fotogramas=6, carpeta_salida=str(tmp_path))
    video = guardar_mp4(crear_giro(config), "prueba", config)
    assert imageio_ffmpeg.count_frames_and_secs(str(video))[0] == 6
    with Image.open(guardar_gif(crear_giro(config), "prueba", config)) as gif:
        assert gif.n_frames == 6
        assert gif.size == (config.ancho, config.alto)
