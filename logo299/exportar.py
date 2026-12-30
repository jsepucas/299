"""Guarda las imágenes en disco."""

import xml.etree.ElementTree as ET
from pathlib import Path

ESPACIO_SVG = "http://www.w3.org/2000/svg"


def guardar_png(imagen, nombre, config):
    """Guarda la imagen en la carpeta de salida y devuelve su ruta."""
    carpeta = Path(config.carpeta_salida)
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta = carpeta / f"{nombre}.png"
    imagen.save(ruta)
    return ruta


def guardar_control_geometria(linea, config):
    """Copia el SVG original y dibuja encima el tubo y la línea central."""
    ET.register_namespace("", ESPACIO_SVG)
    raiz = ET.parse(config.svg).getroot()
    # Los metadatos son la firma del archivo original: no valen para esta copia.
    for metadatos in raiz.findall(f"{{{ESPACIO_SVG}}}metadata"):
        raiz.remove(metadatos)
    # Ampliamos el encuadre: el tubo es más grueso que el trazo original.
    x, y, ancho, alto = map(float, raiz.get("viewBox").split())
    margen = config.radio_tubo
    raiz.set("viewBox", f"{x - margen} {y - margen} {ancho + 2 * margen} {alto + 2 * margen}")

    for posiciones, _ in linea:
        puntos = " ".join(f"{x:.3f},{y:.3f}" for x, y in posiciones)
        for color, grosor, opacidad in (("#C77DFF", 2 * config.radio_tubo, 0.4),
                                        ("#FF2D2D", 1, 1)):
            ET.SubElement(raiz, f"{{{ESPACIO_SVG}}}polyline", {
                "points": puntos, "fill": "none", "stroke": color,
                "stroke-width": str(grosor), "stroke-linecap": "round",
                "stroke-opacity": str(opacidad)})

    carpeta = Path(config.carpeta_salida)
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta = carpeta / "control_geometria.svg"
    ET.ElementTree(raiz).write(ruta, encoding="utf-8")
    return ruta
