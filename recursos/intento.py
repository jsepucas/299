# PASO 1: la rejilla. Pinta un degradado de izquierda (oscuro) a derecha (claro).
from PIL import Image, ImageDraw, ImageFont

# --- Lienzo: pantalla del MacBook Pro 14" ---
ANCHO, ALTO = 3024, 1964
CELDA_W, CELDA_H = 8, 14
COLUMNAS = ANCHO // CELDA_W      # 378
FILAS = ALTO // CELDA_H          # 140

# --- Letra: Menlo ya viene en el Mac (0 = normal, 1 = negrita) ---
FUENTE = "/System/Library/Fonts/Menlo.ttc"
normal = ImageFont.truetype(FUENTE, 13, index=0)
negrita = ImageFont.truetype(FUENTE, 13, index=1)

# --- De menos tinta a más tinta ---
CARACTERES = " .'`,:;!i~-_+?][}{1)(|/tfjrxnuvczXYUJCLQOZmwqpdbkhaoMWB"

# --- De más oscuro a más claro: azules para el halo, morados para el cuerpo ---
FONDO = "#080616"
PALETA = ["#1A1953", "#162E93", "#2F2FE4", "#7B2CBF", "#9D4EDD", "#C77DFF", "#E0AAFF"]


def elegir(lista, brillo):
    """Convierte un brillo de 0 a 1 en un elemento de la lista."""
    posicion = int(brillo * len(lista))
    return lista[min(posicion, len(lista) - 1)]


imagen = Image.new("RGB", (ANCHO, ALTO), FONDO)
lapiz = ImageDraw.Draw(imagen)

for fila in range(FILAS):
    for columna in range(COLUMNAS):
        brillo = columna / (COLUMNAS - 1)   # <- en el paso 3 esto será la luz del logo
        letra = elegir(CARACTERES, brillo)
        color = elegir(PALETA, brillo)
        fuente = negrita if brillo > 0.62 else normal
        lapiz.text((columna * CELDA_W, fila * CELDA_H), letra, fill=color, font=fuente)

imagen.save("paso1.png")
print(f"Listo: {COLUMNAS} columnas x {FILAS} filas")
