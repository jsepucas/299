# 299

Mi logo, dibujado con caracteres de teclado. Primero como fondo de pantalla
(3024×1964) y, más adelante, girando en 3D.

## Preparar

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Probar, sin guardar nada

```
python main.py previa                       # la imagen fija
python main.py previa --angulo 45           # girada 45 grados
python main.py previa --giro                # girando en bucle
python main.py previa --giro --balanceo 10  # cambiando un valor
python main.py previa --control geometria   # línea central sobre el SVG original
python main.py previa --control degradado   # solo la rejilla de letras
```

La ventana se cierra con Esc. No crea archivos en el proyecto.

## Guardar en salida/

```
python main.py guardar fondo   # fondo-299.png
python main.py guardar giro    # giro-299.mp4 (tarda unos 40 segundos)
python main.py guardar gif     # giro-299.gif
python main.py guardar fondo --nombre halo-grande --halo-alcance 70
```

Si el archivo ya existe, pregunta antes de sobrescribirlo.

## Ajustes

Sirven igual para `previa` y `guardar`. Si no los pones, se usa el valor de `logo299/config.py`.

| Opción | Qué cambia |
|---|---|
| `--balanceo` | cuánto sube y baja al girar |
| `--escala` | tamaño del logo |
| `--radio-tubo` | grosor del trazo |
| `--halo-intensidad` | fuerza del halo |
| `--halo-alcance` | hasta dónde llega el halo |
| `--resplandor-fuerza` | fuerza del resplandor |

## Tests

```
python -m pytest
```
