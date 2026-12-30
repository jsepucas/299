"""Punto de entrada: python main.py previa | guardar"""

import argparse
import math
from dataclasses import replace
from pathlib import Path

from logo299.config import Config, version_pequena
from logo299.control import CONTROLES
from logo299.exportar import guardar_gif, guardar_mp4, guardar_png
from logo299.fotograma import crear_fotograma, crear_giro
from logo299.geometria import ajustar_densidad

ARCHIVOS = {"fondo": "fondo-299.png", "giro": "giro-299.mp4", "gif": "giro-299.gif"}


# --- Opciones: las mismas para la previa y para guardar ---

def numero(texto):
    valor = float(texto)
    if not math.isfinite(valor):
        raise ValueError
    return valor


def positivo(texto):
    valor = numero(texto)
    if valor <= 0:
        raise argparse.ArgumentTypeError("debe ser mayor que 0")
    return valor


def no_negativo(texto):
    valor = numero(texto)
    if valor < 0:
        raise argparse.ArgumentTypeError("no puede ser negativo")
    return valor


# Cada nombre es un valor de Config. Para añadir una opción basta con otra línea.
AJUSTES = {
    "balanceo": (numero, "cuánto sube y baja al girar"),
    "escala": (positivo, "tamaño del logo"),
    "radio_tubo": (positivo, "grosor del trazo"),
    "halo_intensidad": (no_negativo, "fuerza del halo"),
    "halo_alcance": (positivo, "hasta dónde llega el halo"),
    "resplandor_fuerza": (no_negativo, "fuerza del resplandor"),
}


def opciones_comunes():
    comunes = argparse.ArgumentParser(add_help=False)
    comunes.add_argument("--angulo", type=numero, help="giro de la imagen fija, en grados")
    for nombre, (tipo, ayuda) in AJUSTES.items():
        comunes.add_argument(f"--{nombre.replace('_', '-')}", f"--{nombre}", dest=nombre,
                             type=tipo, help=f"{ayuda} (ahora {getattr(Config(), nombre)})")
    return comunes


def crear_lector():
    lector = argparse.ArgumentParser(description="Logo 299 en caracteres")
    comandos = lector.add_subparsers(dest="comando", required=True)
    comunes = opciones_comunes()

    previa = comandos.add_parser("previa", parents=[comunes], help="ver sin guardar nada")
    modo = previa.add_mutually_exclusive_group()
    modo.add_argument("--giro", action="store_true", help="el logo girando en bucle")
    modo.add_argument("--control", choices=CONTROLES, help="imagen de control")

    guardar = comandos.add_parser("guardar", parents=[comunes], help="guardar en salida/")
    guardar.add_argument("que", choices=ARCHIVOS)
    guardar.add_argument("--nombre", help="otro nombre para el archivo")
    return lector


def configurar(opciones):
    """La configuración de config.py con los cambios pedidos en el comando."""
    cambios = {nombre: getattr(opciones, nombre) for nombre in AJUSTES
               if getattr(opciones, nombre) is not None}
    return ajustar_densidad(replace(Config(), **cambios))


# --- Comandos ---

def previa(opciones, config):
    from logo299.ventana import mostrar  # solo la previa necesita abrir ventanas

    if opciones.giro:
        config = version_pequena(config)
        fotogramas = crear_giro(config)
    elif opciones.control:
        fotogramas = [CONTROLES[opciones.control](config)]
    else:
        fotogramas = [crear_fotograma(opciones.angulo or 0, config)]
    print("Previa abierta. Ciérrala con Esc.")
    mostrar(fotogramas, "Previa 299", config)


def elegir_ruta(que, nombre, config):
    """Ruta donde guardar, o None si el archivo existe y no se quiere sobrescribir."""
    habitual = Path(ARCHIVOS[que])
    if nombre is not None:
        nombre = nombre.removesuffix(habitual.suffix)
        if not nombre or nombre.startswith(".") or Path(nombre).name != nombre:
            raise ValueError("--nombre debe ser solo un nombre, sin carpetas")
        habitual = Path(nombre + habitual.suffix)
    ruta = Path(config.carpeta_salida) / habitual
    if ruta.exists():
        try:
            respuesta = input(f"{ruta} ya existe. ¿Sobrescribirlo? [s/N] ")
        except EOFError:  # nadie puede contestar: mejor no tocarlo
            respuesta = ""
        if respuesta.strip().lower() not in ("s", "si", "sí"):
            return None
    return ruta


def guardar(opciones, config):
    ruta = elegir_ruta(opciones.que, opciones.nombre, config)
    if ruta is None:
        print("No he guardado nada. Puedes elegir otro nombre con --nombre.")
        return
    print("Generando...")
    if opciones.que == "fondo":
        guardar_png(crear_fotograma(opciones.angulo or 0, config), ruta)
    elif opciones.que == "giro":
        guardar_mp4(crear_giro(config), ruta, config)
    else:
        config = version_pequena(config)
        guardar_gif(crear_giro(config), ruta, config)
    print(f"Guardado: {ruta}")


def main(argumentos=None):
    lector = crear_lector()
    opciones = lector.parse_args(argumentos)
    es_fija = (opciones.que == "fondo" if opciones.comando == "guardar"
               else not (opciones.giro or opciones.control))
    if opciones.angulo is not None and not es_fija:
        lector.error("--angulo solo sirve para la imagen fija")
    try:
        config = configurar(opciones)
        (previa if opciones.comando == "previa" else guardar)(opciones, config)
    except ValueError as error:
        lector.error(str(error))
    except KeyboardInterrupt:
        print("\nCancelado.")


if __name__ == "__main__":
    main()
