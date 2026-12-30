"""Todos los valores ajustables del proyecto, en un solo sitio."""

from dataclasses import dataclass, replace


@dataclass(frozen=True)  # frozen: nadie puede cambiar un valor por accidente
class Config:
    # --- Lienzo: pantalla del MacBook Pro de 14" ---
    ancho: int = 3024
    alto: int = 1964

    # --- Mapa de luz: cada píxel del mapa ocupa q x q píxeles de pantalla ---
    q: int = 2

    # --- Rejilla (el tamaño de celda debe ser múltiplo de q) ---
    celda_ancho: int = 8
    celda_alto: int = 14

    # --- Geometría, en unidades del SVG ---
    svg: str = "recursos/logo-299.svg"
    paso: float = 0.45            # distancia entre posiciones de la línea central
    puntos_por_anillo: int = 128
    radio_tubo: float = 11.0
    radio_curvas: float = 60      # el de los círculos del logo
    separacion_maxima: float = 0.8  # entre puntos, en píxeles del mapa de luz

    # --- Escena ---
    escala: float = 2.9           # píxeles de pantalla por unidad del SVG
    distancia_camara: float = 1600  # en unidades del SVG

    # --- Luz: de dónde viene (X derecha, Y abajo, Z hacia la cámara) y cuánto suma ---
    luz: tuple = (-0.45, -0.75, 0.5)
    luz_ambiente: float = 0.47
    luz_difusa: float = 0.38
    luz_brillo: float = 0.35      # el reflejo pequeño e intenso
    exponente_brillo: int = 10
    luz_contraria: float = 0.10   # la cara opuesta no queda negra

    # --- Halo ---
    halo_intensidad: float = 0.27
    halo_alcance: float = 47      # en píxeles: cuanto mayor, más lejos llega

    # --- Letra ---
    fuente: str = "/System/Library/Fonts/Menlo.ttc"
    fuente_tamano: int = 13
    indice_normal: int = 0
    indice_negrita: int = 1

    # --- Del brillo al carácter, de menos tinta a más ---
    caracteres: str = " .'`,:;!i~-_+?][}{1)(|/tfjrxnuvczXYUJCLQOZmwqpdbkhaoMWB"
    exponente_caracter: float = 0.9
    brillo_minimo: float = 0.03   # por debajo, la celda queda vacía
    brillo_negrita: float = 0.62  # a partir de aquí, negrita

    variacion: float = 0.05       # cambia algo la letra para que no se repita
    semilla: int = 299

    # --- Resplandor: copia desenfocada que se suma encima ---
    resplandor_radio: float = 14
    resplandor_fuerza: float = 0.45

    # --- Del brillo al color: (brillo, color). Entre dos puntos se interpola ---
    paleta: tuple = (
        (0.00, "#080616"),  # fondo
        (0.03, "#1A1953"),  # halo
        (0.18, "#162E93"),
        (0.32, "#2F2FE4"),
        (0.47, "#7B2CBF"),  # cuerpo
        (0.62, "#9D4EDD"),
        (0.82, "#C77DFF"),
        (1.00, "#E0AAFF"),  # brillo
    )

    # --- Giro: una vuelta completa ---
    fotogramas: int = 180         # 360 / 180 = 2 grados entre uno y otro
    fps: int = 30                 # 180 / 30 = 6 segundos
    balanceo: float = 10         # sube y baja, en unidades del SVG (0 = apagado)
    calidad_video: int = 16       # crf de H.264: menos es mejor y pesa más

    # --- Ventana de la previa ---
    ocupacion_ventana: float = 0.85  # parte de la pantalla que puede ocupar

    # --- Archivos ---
    carpeta_salida: str = "salida"

    # --- Valores que se calculan a partir de los anteriores ---
    @property
    def columnas(self):
        return self.ancho // self.celda_ancho

    @property
    def filas(self):
        return self.alto // self.celda_alto

    @property
    def margen_x(self):
        return (self.ancho - self.columnas * self.celda_ancho) // 2

    @property
    def margen_y(self):
        return (self.alto - self.filas * self.celda_alto) // 2

    @property
    def forma_mapa(self):
        """Tamaño del mapa de luz como (filas, columnas), al estilo de numpy."""
        return self.alto // self.q, self.ancho // self.q


def version_pequena(config):
    """La misma imagen en un lienzo de la mitad, para la previa del giro y el GIF.

    Las letras miden lo mismo: no se escala la imagen, se dibuja otra más pequeña.
    Lo que se mide en píxeles se reduce igual que el lienzo, para que las
    proporciones no cambien.
    """
    alto = config.alto // 2
    return replace(config, ancho=config.ancho // 2, alto=alto - alto % config.celda_alto,
                   escala=config.escala / 2, halo_alcance=config.halo_alcance / 2,
                   fotogramas=config.fotogramas // 2, fps=config.fps // 2)
