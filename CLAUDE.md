# Logo 299 en caracteres

**Objetivo:** fondo PNG de 3024×1964 con el logo 299 en caracteres y, después, un
bucle girando en 3D. Especificación completa: `PROMPT-logo-299.md`.

**Fase actual:** fondo completo (fases 3 y 4 hechas juntas a petición del usuario).
El aspecto a conseguir es el de `recursos/fondo-299-prueba.png`. El giro (fase 7) también
funciona. Falta ajustar el diseño a gusto del usuario.

## Arquitectura
`SVG -> geometria -> escena(ángulo) -> halo -> rejilla -> dibujo -> exportar`

`fotograma.crear_fotograma(angulo, config)` une todos los pasos.

## Comandos
- `.venv/bin/python main.py fondo`
- `.venv/bin/python main.py giro` (MP4) y `gif`
- `.venv/bin/python main.py degradado`
- `.venv/bin/python main.py geometria`
- `.venv/bin/python -m pytest`

## Reglas
- Una fase cada vez: tests, mirar la imagen, explicar, un commit y esperar el OK.
- Todo en español sencillo. Funciones antes que clases.
- Ningún número suelto: todo en `logo299/config.py`.
- No subir nada a GitHub ni borrar archivos del usuario sin permiso.

## Decisiones
- El logo está tumbado a propósito: ni ponerlo de pie ni explicarlo.
- Es 3D de verdad; el fondo es el fotograma a 0°.
- El color sale de una sola paleta por brillo: halo hasta 0,32, cuerpo desde 0,47.
- Paso de 0,45 y no 0,5: con 0,5 los puntos se separan más de 0,8·q en las curvas.
- Las dos puntas del tubo se cierran con media esfera, como el extremo redondo del SVG.
- El SVG tiene las coordenadas redondeadas: el centro real es (440,15, 100,10).
- D = 1600 en unidades del SVG: en píxeles, el giro deformaría mucho el logo.
- El GIF usa `CONFIG_GIF`: lienzo de la mitad, dibujado aparte y nunca escalado.
- El balanceo vertical existe, apagado por defecto (`balanceo`).
