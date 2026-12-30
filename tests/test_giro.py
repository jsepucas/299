"""Tests de la animación."""

from dataclasses import replace

import imageio_ffmpeg
import numpy as np
from PIL import Image

from logo299.config import Config, version_pequena
from logo299.exportar import guardar_gif, guardar_mp4
from logo299.fotograma import angulos_del_giro, crear_fotograma, crear_giro

PEQUENA = version_pequena(Config())


def test_la_vuelta_no_repite_el_primer_fotograma():
    angulos = angulos_del_giro(Config())
    assert len(angulos) == 180
    assert angulos[0] == 0 and angulos[-1] == 358


def test_el_balanceo_cierra_el_bucle():
    config, quieto = replace(PEQUENA, balanceo=10), replace(PEQUENA, balanceo=0)
    inicio, final = crear_fotograma(0, config), crear_fotograma(360, config)
    assert np.array_equal(np.asarray(inicio), np.asarray(final))
    assert crear_fotograma(45, config) != crear_fotograma(45, quieto)


def test_video_y_gif_guardan_todos_los_fotogramas(tmp_path):
    config = replace(PEQUENA, fotogramas=6)
    video, animacion = tmp_path / "prueba.mp4", tmp_path / "prueba.gif"
    guardar_mp4(crear_giro(config), video, config)
    guardar_gif(crear_giro(config), animacion, config)
    assert imageio_ffmpeg.count_frames_and_secs(str(video))[0] == 6
    with Image.open(animacion) as gif:
        assert gif.n_frames == 6
        assert gif.size == (config.ancho, config.alto)


def test_version_pequena_conserva_las_proporciones():
    assert (PEQUENA.ancho, PEQUENA.alto) == (1512, 980)
    assert PEQUENA.fotogramas / PEQUENA.fps == Config().fotogramas / Config().fps
    assert PEQUENA.escala / PEQUENA.ancho == Config().escala / Config().ancho
