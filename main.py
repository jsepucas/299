"""Punto de entrada: python main.py <comando>"""

import argparse

from logo299.config import CONFIG_GIF, Config
from logo299.dibujo import dibujar
from logo299.exportar import guardar_control_geometria, guardar_gif, guardar_mp4, guardar_png
from logo299.fotograma import crear_fotograma, crear_giro
from logo299.geometria import leer_linea_central
from logo299.rejilla import brillo_por_celda, mapa_degradado


def degradado(config):
    """Imagen de control de la rejilla, sin logo."""
    brillo = brillo_por_celda(mapa_degradado(config), config)
    return guardar_png(dibujar(brillo, config), "degradado", config)


def geometria(config):
    """Imagen de control: la línea central calculada sobre el SVG original."""
    return guardar_control_geometria(leer_linea_central(config), config)


def fondo(config):
    """El fondo de pantalla: el logo visto de frente."""
    return guardar_png(crear_fotograma(0, config), "fondo-299", config)


def giro(config):
    """Una vuelta completa, en vídeo a resolución nativa."""
    return guardar_mp4(crear_giro(config), "giro-299", config)


def giro_gif(_):
    """La misma vuelta en un GIF más pequeño, con su propia configuración."""
    return guardar_gif(crear_giro(CONFIG_GIF), "giro-299", CONFIG_GIF)


COMANDOS = {"fondo": fondo, "giro": giro, "gif": giro_gif, "degradado": degradado, "geometria": geometria}

if __name__ == "__main__":
    lector = argparse.ArgumentParser(description="Logo 299 en caracteres")
    lector.add_argument("comando", choices=COMANDOS)
    comando = lector.parse_args().comando
    print(f"Listo: {COMANDOS[comando](Config())}")
