"""Punto de entrada: python main.py <comando>"""

import argparse

from logo299.config import Config
from logo299.dibujo import dibujar
from logo299.exportar import guardar_control_geometria, guardar_png
from logo299.geometria import leer_linea_central
from logo299.rejilla import brillo_por_celda, mapa_degradado


def degradado(config):
    """Imagen de control de la rejilla, sin logo."""
    brillo = brillo_por_celda(mapa_degradado(config), config)
    return guardar_png(dibujar(brillo, config), "degradado", config)


def geometria(config):
    """Imagen de control: la línea central calculada sobre el SVG original."""
    return guardar_control_geometria(leer_linea_central(config), config)


COMANDOS = {"degradado": degradado, "geometria": geometria}

if __name__ == "__main__":
    lector = argparse.ArgumentParser(description="Logo 299 en caracteres")
    lector.add_argument("comando", choices=COMANDOS)
    comando = lector.parse_args().comando
    print(f"Listo: {COMANDOS[comando](Config())}")
