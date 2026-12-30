"""Tests de la fase 2: línea central y tubo."""

import numpy as np
import pytest

from logo299.config import Config
from logo299.geometria import centro, crear_tubo, leer_linea_central, puntas_libres

CONFIG = Config()

# Coordenadas copiadas a mano del SVG, para no depender de svgpathtools.
# Los extremos están redondeados a dos decimales: la cuerda mide 119,997 y no 120.
# Por eso el centro real de cada arco queda a 0,4 unidades del centro ideal.
RADIO = 60
ARCOS = np.array([[[54, 151.96], [114, 48.04]],
                  [[354, 48.04], [294, 151.96]],
                  [[294, 151.96], [354, 48.04]],
                  [[594, 48.04], [534, 151.96]],
                  [[534, 151.96], [594, 48.04]],
                  [[774, 151.96], [855.96, 130]]])
SENTIDOS = [1, 1, 1, 1, 1, 0]  # el "sweep" de cada arco en el SVG
RECTAS = np.array([[[114, 48.04], [294, 151.96]],
                   [[354, 48.04], [534, 151.96]],
                   [[594, 48.04], [774, 151.96]]])


@pytest.fixture(scope="module")
def linea():
    return leer_linea_central(CONFIG)


@pytest.fixture(scope="module")
def tubo():
    return crear_tubo(CONFIG)


def distancia_a_recta(puntos, inicio, fin):
    direccion = fin - inicio
    t = np.clip((puntos - inicio) @ direccion / (direccion @ direccion), 0, 1)
    return np.linalg.norm(puntos - (inicio + t[:, None] * direccion), axis=1)


def centro_del_arco(inicio, fin, sentido):
    """Pitágoras: radio² = (media cuerda)² + (distancia del centro a la cuerda)²."""
    cuerda = fin - inicio
    largo = np.hypot(*cuerda)
    perpendicular = np.array([-cuerda[1], cuerda[0]]) / largo
    lado = 1 if sentido else -1
    return (inicio + fin) / 2 + lado * np.sqrt(RADIO**2 - (largo / 2)**2) * perpendicular


def largo_del_arco(inicio, fin):
    return 2 * RADIO * np.arcsin(np.hypot(*(fin - inicio)) / (2 * RADIO))


def test_linea_central_coincide_con_el_svg(linea):
    puntos = np.concatenate([posiciones for posiciones, _ in linea])
    centros = [centro_del_arco(*arco, s) for arco, s in zip(ARCOS, SENTIDOS)]
    a_circulos = [abs(np.linalg.norm(puntos - c, axis=1) - RADIO) for c in centros]
    a_rectas = [distancia_a_recta(puntos, *recta) for recta in RECTAS]
    assert np.min(a_circulos + a_rectas, axis=0).max() < 1e-6


def test_linea_central_recorre_todo_el_svg(linea):
    arcos = [largo_del_arco(*arco) for arco in ARCOS]
    recta = np.hypot(180, 103.92)
    esperado = [arcos[0] + recta, arcos[1] + arcos[2] + recta,
                arcos[3] + arcos[4] + recta + arcos[5]]
    medido = [np.linalg.norm(np.diff(p, axis=0), axis=1).sum() for p, _ in linea]
    assert medido == pytest.approx(esperado, abs=0.01)


def test_solo_hay_dos_puntas(linea):
    puntas = np.array([punto for punto, _ in puntas_libres(linea, CONFIG)])
    assert puntas == pytest.approx(np.array([[54, 151.96], [855.96, 130]]))


def test_normales_miden_uno_y_miran_hacia_fuera(tubo, linea):
    puntos, normales = tubo
    assert np.linalg.norm(normales, axis=1) == pytest.approx(1)
    # Si bajamos un radio en contra de la normal, volvemos a la línea central (z = 0).
    assert abs(puntos - CONFIG.radio_tubo * normales)[:, 2].max() < 1e-9


def test_separacion_entre_puntos_a_cero_grados(linea):
    """En pantalla debe ser menor que 0,8·q, o el tubo tendrá huecos."""
    limite = 0.8 * CONFIG.q
    anillo = 2 * np.pi * CONFIG.radio_tubo / CONFIG.puntos_por_anillo
    assert anillo * CONFIG.escala < limite
    # A lo largo, el peor sitio es la parte exterior de las curvas.
    for posiciones, tangentes in linea:
        n = np.stack([-tangentes[:, 1], tangentes[:, 0]], axis=1)
        for lado in (1, -1):
            borde = posiciones + lado * CONFIG.radio_tubo * n
            saltos = np.linalg.norm(np.diff(borde, axis=0), axis=1)
            assert saltos.max() * CONFIG.escala < limite


def test_el_tubo_queda_centrado(tubo, linea):
    puntos, _ = tubo
    assert centro(linea) == pytest.approx([440.15, 100.10], abs=0.01)
    assert abs(puntos.max(axis=0) + puntos.min(axis=0)).max() < 12
