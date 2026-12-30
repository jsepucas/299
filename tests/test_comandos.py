"""Tests de los comandos previa y guardar."""

import os
from dataclasses import replace
from pathlib import Path

import pytest
from scipy.ndimage import binary_closing

os.environ["SDL_VIDEODRIVER"] = "dummy"  # ventanas invisibles durante los tests

import pygame

import main
from logo299 import ventana
from logo299.config import Config
from logo299.escena import mapa_de_luz
from logo299.geometria import ajustar_densidad, crear_tubo

PROYECTO = Path(__file__).parent.parent
AJUSTES = ["--balanceo", "10", "--escala", "2.5", "--radio_tubo", "13",
           "--halo-intensidad", "0.2", "--halo_alcance", "60", "--resplandor-fuerza", "0.3"]


def archivos_del_proyecto():
    """Ruta y fecha de cada archivo, sin contar lo que crean Python, pytest y git."""
    ajenos = {".venv", ".git", "__pycache__", ".pytest_cache"}
    return {(ruta, ruta.stat().st_mtime_ns) for ruta in PROYECTO.rglob("*")
            if ruta.is_file() and not ajenos & set(ruta.parts)}


@pytest.fixture
def salida(tmp_path, monkeypatch):
    """Guarda en una carpeta de prueba, con una vuelta de 8 fotogramas."""
    config = replace(Config(), carpeta_salida=str(tmp_path / "salida"), fotogramas=8)
    monkeypatch.setattr(main, "Config", lambda: config)
    return tmp_path / "salida"


@pytest.mark.parametrize("opciones", [
    [], ["--angulo", "45"], ["--giro", "--balanceo", "10"],
    ["--control", "degradado"], ["--control", "geometria"],
])
def test_la_previa_no_crea_archivos_en_el_proyecto(opciones, salida, monkeypatch):
    # La ventana se cierra sola en la quinta comprobación.
    vueltas = iter([False] * 4)
    monkeypatch.setattr(ventana, "_quiere_cerrar", lambda: next(vueltas, True))
    antes = archivos_del_proyecto()
    main.main(["previa", *opciones])
    assert archivos_del_proyecto() == antes
    assert not salida.exists()
    assert next(vueltas, "gastadas") == "gastadas"  # la ventana llegó a abrirse


def test_escape_cierra_la_ventana():
    pygame.display.init()
    pygame.event.clear()
    assert not ventana._quiere_cerrar()
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
    assert ventana._quiere_cerrar()
    pygame.display.quit()


def test_previa_y_guardar_entienden_las_mismas_opciones():
    lector = main.crear_lector()
    previa = main.configurar(lector.parse_args(["previa", "--giro", *AJUSTES]))
    guardar = main.configurar(lector.parse_args(["guardar", "gif", *AJUSTES]))
    assert previa == guardar
    assert (previa.balanceo, previa.escala, previa.radio_tubo) == (10, 2.5, 13)
    assert (previa.halo_intensidad, previa.halo_alcance, previa.resplandor_fuerza) == (0.2, 60, 0.3)


def test_previa_y_guardado_dibujan_lo_mismo(salida, monkeypatch):
    vistas, guardadas = [], []
    monkeypatch.setattr(ventana, "mostrar", lambda f, titulo, config: vistas.extend(f))
    monkeypatch.setattr(main, "guardar_gif", lambda f, ruta, config: guardadas.extend(f))
    main.main(["previa", "--giro", *AJUSTES])
    main.main(["guardar", "gif", *AJUSTES])
    assert len(vistas) == 4 and vistas == guardadas


def test_guardar_crea_los_tres_archivos(salida):
    for que in ("fondo", "giro", "gif"):
        main.main(["guardar", que])
    assert {ruta.name for ruta in salida.iterdir()} == set(main.ARCHIVOS.values())


@pytest.mark.parametrize("respuesta, cambia", [("", False), ("n", False), ("s", True)])
def test_no_sobrescribe_sin_permiso(salida, monkeypatch, respuesta, cambia):
    salida.mkdir()
    archivo = salida / "fondo-299.png"
    archivo.write_bytes(b"original")
    monkeypatch.setattr("builtins.input", lambda pregunta: respuesta)
    main.main(["guardar", "fondo"])
    assert (archivo.read_bytes() != b"original") == cambia


def test_otro_nombre_respeta_el_archivo_que_habia(salida):
    salida.mkdir()
    (salida / "fondo-299.png").write_bytes(b"original")
    main.main(["guardar", "fondo", "--nombre", "azul.png", "--angulo", "30"])
    assert (salida / "fondo-299.png").read_bytes() == b"original"
    assert (salida / "azul.png").exists()


@pytest.mark.parametrize("argumentos", [
    ["guardar", "fondo", "--nombre", "../fuera"],
    ["guardar", "giro", "--angulo", "45"],
    ["previa", "--escala", "0"],
    ["previa", "--escala", "1000"],
    ["guardar", "giro", "--balanceo", "500"],
])
def test_opciones_imposibles_dan_error_y_no_guardan(salida, argumentos):
    with pytest.raises(SystemExit):
        main.main(argumentos)
    assert not salida.exists()


def test_la_densidad_no_cambia_el_diseno_original():
    assert ajustar_densidad(Config()) == Config()


@pytest.mark.parametrize("cambios", [{"radio_tubo": 25}, {"escala": 3.4}])
def test_un_logo_mas_grande_o_grueso_no_tiene_huecos(cambios):
    config = ajustar_densidad(replace(Config(), **cambios))
    _, silueta = mapa_de_luz(*crear_tubo(config), 0, config)
    cerrada = binary_closing(silueta, iterations=3)
    assert (cerrada & ~silueta).sum() / cerrada.sum() < 0.01
