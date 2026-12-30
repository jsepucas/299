"""SVG -> línea central -> tubo de puntos con sus normales.

Ejes: X a la derecha, Y hacia abajo (como en la imagen) y Z hacia la cámara.
"""

from dataclasses import replace

import numpy as np
from svgpathtools import svg2paths


def leer_linea_central(config):
    """Devuelve, por cada trazado del SVG, sus (posiciones, tangentes)."""
    trazados, _ = svg2paths(config.svg)
    return [_recorrer(trazado, config.paso) for trazado in trazados]


def _recorrer(trazado, paso):
    """Avanza por cada segmento a pasos iguales, con sus dos extremos incluidos.

    Las uniones salen repetidas a propósito: la dirección cambia un poco de un
    segmento a otro, y con un anillo para cada una no queda hueco entre ellos.
    """
    posiciones, tangentes = [], []
    for segmento in trazado:
        cuantos = int(np.ceil(segmento.length() / paso))
        for t in np.linspace(0, 1, cuantos + 1):
            posiciones.append(segmento.point(t))
            tangentes.append(segmento.unit_tangent(t))
    return _a_xy(posiciones), _a_xy(tangentes)


def _a_xy(complejos):
    """svgpathtools guarda cada punto como un número complejo x + yj."""
    complejos = np.array(complejos)
    return np.stack([complejos.real, complejos.imag], axis=1)


def centro(linea):
    """Centro de la caja que contiene toda la línea central."""
    todas = np.concatenate([posiciones for posiciones, _ in linea])
    return (todas.min(axis=0) + todas.max(axis=0)) / 2


def ajustar_densidad(config):
    """Pone los puntos necesarios para que un logo más grande o grueso no tenga huecos."""
    # Si no cabe, mejor avisar ya que calcular millones de puntos para nada.
    todas = np.concatenate([posiciones for posiciones, _ in leer_linea_central(config)])
    medidas = (np.ptp(todas, axis=0) + 2 * config.radio_tubo) * config.escala
    if medidas[0] > config.ancho or medidas[1] > config.alto:
        raise ValueError("El logo no cabe en la imagen: baja la escala o el radio del tubo")

    limite = config.separacion_maxima * config.q / config.escala  # en unidades del SVG
    anillo = int(np.ceil(2 * np.pi * config.radio_tubo / limite))
    # Por fuera de las curvas los puntos se separan más que en la línea central.
    paso = limite / (1 + config.radio_tubo / config.radio_curvas)
    return replace(config, puntos_por_anillo=max(config.puntos_por_anillo, anillo),
                   paso=min(config.paso, paso))


def puntas_libres(linea, config):
    """Extremos donde el logo se acaba de verdad: (posición, dirección hacia fuera).

    Desde cada extremo avanzamos un radio. Si allí hay más línea, es una unión
    entre trazados; si no hay nada cerca, es una punta.
    """
    todas = np.concatenate([posiciones for posiciones, _ in linea])
    puntas = []
    for posiciones, tangentes in linea:
        for punto, fuera in ((posiciones[0], -tangentes[0]), (posiciones[-1], tangentes[-1])):
            sonda = punto + config.radio_tubo * fuera
            distancia = np.linalg.norm(todas - sonda, axis=1).min()
            if distancia > config.radio_tubo / 2:
                puntas.append((punto, fuera))
    return puntas


def _anillos(tangentes, config):
    """Direcciones de un anillo alrededor de cada tangente: cos(a)·n + sin(a)·z."""
    a = np.linspace(0, 2 * np.pi, config.puntos_por_anillo, endpoint=False)
    n = np.stack([-tangentes[:, 1], tangentes[:, 0]], axis=1)
    plano = n[:, None, :] * np.cos(a)[None, :, None]
    z = np.broadcast_to(np.sin(a)[None, :, None], (len(n), len(a), 1))
    return np.concatenate([plano, z], axis=2)


def _tapa(punto, fuera, config):
    """Media esfera que cierra una punta, como el extremo redondo del SVG."""
    cuantos = int(np.ceil(np.pi / 2 * config.radio_tubo / config.paso))
    b = np.linspace(0, np.pi / 2, cuantos + 1)[:, None, None]
    anillo = _anillos(fuera[None, :], config)
    normales = np.cos(b) * anillo + np.sin(b) * np.append(fuera, 0)
    return np.append(punto, 0) + config.radio_tubo * normales, normales


def crear_tubo(config):
    """Puntos de la superficie y sus normales, con el logo centrado en el origen."""
    linea = leer_linea_central(config)
    puntos, normales = [], []
    for posiciones, tangentes in linea:
        direcciones = _anillos(tangentes, config)
        eje = np.pad(posiciones, ((0, 0), (0, 1)))[:, None, :]  # añade z = 0
        puntos.append(eje + config.radio_tubo * direcciones)
        normales.append(direcciones)
    for punto, fuera in puntas_libres(linea, config):
        tapa, direcciones = _tapa(punto, fuera, config)
        puntos.append(tapa)
        normales.append(direcciones)

    puntos = np.concatenate([p.reshape(-1, 3) for p in puntos])
    normales = np.concatenate([n.reshape(-1, 3) for n in normales])
    return puntos - np.append(centro(linea), 0), normales
