"""Todos los valores ajustables del proyecto, en un solo sitio."""

from dataclasses import dataclass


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

    # --- Escena ---
    escala: float = 2.9           # píxeles de pantalla por unidad del SVG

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

    # --- Del brillo al color: (brillo, color). Entre dos puntos se interpola ---
    paleta: tuple = (
        (0.00, "#080616"),  # fondo
        (0.09, "#1A1953"),  # halo
        (0.18, "#162E93"),
        (0.27, "#2F2FE4"),
        (0.42, "#7B2CBF"),  # cuerpo
        (0.62, "#9D4EDD"),
        (0.82, "#C77DFF"),
        (1.00, "#E0AAFF"),  # brillo
    )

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
