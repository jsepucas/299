"""Ventana de la previa. Todo se queda en memoria: no crea ningún archivo."""

import os

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")  # sin mensaje de bienvenida
import pygame
from PIL import Image


def _medida_que_cabe(medida, config):
    """Reduce la medida, si hace falta, para que la ventana quepa en la pantalla."""
    pantalla = pygame.display.get_desktop_sizes()[0]
    factor = min(1, *(config.ocupacion_ventana * p / m for p, m in zip(pantalla, medida)))
    return tuple(int(m * factor) for m in medida)


def _quiere_cerrar():
    return any(evento.type == pygame.QUIT
               or (evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE)
               for evento in pygame.event.get())


def mostrar(fotogramas, titulo, config):
    """Enseña los fotogramas en bucle hasta que se cierre. Una imagen fija es un solo fotograma.

    La primera vuelta los muestra según se calculan; las siguientes, de memoria.
    """
    pendientes = iter(fotogramas)
    imagen = next(pendientes)
    pygame.display.init()
    try:
        medida = _medida_que_cabe(imagen.size, config)
        ventana = pygame.display.set_mode(medida)
        pygame.display.set_caption(titulo)
        reloj = pygame.time.Clock()
        listos, turno = [], 0
        while not _quiere_cerrar():
            if imagen is not None:
                reducida = imagen.resize(medida, Image.Resampling.LANCZOS)
                listos.append(pygame.image.frombytes(reducida.tobytes(), medida, "RGB"))
                turno = len(listos) - 1
            else:
                turno = (turno + 1) % len(listos)
            ventana.blit(listos[turno], (0, 0))
            pygame.display.flip()
            reloj.tick(config.fps)
            imagen = next(pendientes, None)
    finally:
        pygame.display.quit()
