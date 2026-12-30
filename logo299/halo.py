"""Brillo que se apaga al alejarse del logo."""

import numpy as np
from scipy.ndimage import distance_transform_edt


def anadir_halo(mapa, silueta, config):
    """Rellena lo que queda fuera de la silueta con el halo."""
    distancia = distance_transform_edt(~silueta) * config.q  # en píxeles de pantalla
    halo = config.halo_intensidad * np.exp(-distancia / config.halo_alcance)
    return np.where(silueta, mapa, halo)
