"""Imágenes de control: sirven para comprobar una parte del programa."""

import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageDraw

from logo299.dibujo import dibujar
from logo299.geometria import leer_linea_central
from logo299.rejilla import brillo_por_celda, mapa_degradado


def control_degradado(config):
    """La rejilla de letras y colores, sin logo."""
    return dibujar(brillo_por_celda(mapa_degradado(config), config), config)


def _svg_original(config):
    """El SVG dibujado por macOS, sin usar nuestro código: así la prueba es de verdad."""
    with tempfile.TemporaryDirectory() as carpeta:
        subprocess.run(["qlmanage", "-t", "-s", str(config.ancho), "-o", carpeta, config.svg],
                       check=True, capture_output=True)
        with Image.open(Path(carpeta) / f"{Path(config.svg).name}.png") as imagen:
            imagen = imagen.convert("RGBA")
    fondo = Image.new("RGBA", imagen.size, "white")
    return Image.alpha_composite(fondo, imagen).convert("RGB")


def control_geometria(config):
    """Trazo original en negro, línea calculada en rojo y grosor del tubo en lila."""
    imagen = _svg_original(config)
    x0, y0, ancho, alto = map(float, ET.parse(config.svg).getroot().get("viewBox").split())
    escala = imagen.width / ancho
    margen_y = (imagen.height - alto * escala) / 2  # macOS lo centra en un cuadrado

    linea = [[((x - x0) * escala, (y - y0) * escala + margen_y) for x, y in posiciones]
             for posiciones, _ in leer_linea_central(config)]
    radio = config.radio_tubo * escala
    tubo = Image.new("L", imagen.size, 0)
    lapiz = ImageDraw.Draw(tubo)
    for trazado in linea:
        for x, y in trazado:
            lapiz.ellipse((x - radio, y - radio, x + radio, y + radio), fill=100)
    imagen.paste("#C77DFF", mask=tubo)

    lapiz = ImageDraw.Draw(imagen)
    for trazado in linea:
        lapiz.line(trazado, fill="#FF2D2D", width=4)
    centro_y, media = imagen.height / 2, alto * escala / 2 + radio
    return imagen.crop((0, int(centro_y - media), imagen.width, int(centro_y + media)))


CONTROLES = {"degradado": control_degradado, "geometria": control_geometria}
