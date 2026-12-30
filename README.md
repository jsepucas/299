# 299

Mi logo, dibujado con caracteres de teclado. Primero como fondo de pantalla
(3024×1964) y, más adelante, girando en 3D.

## Preparar

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usar

```
python main.py fondo       # el fondo de pantalla: salida/fondo-299.png
python main.py degradado   # imagen de control de la rejilla, en salida/
python main.py geometria   # línea central sobre el SVG original, en salida/
python -m pytest           # tests
```
