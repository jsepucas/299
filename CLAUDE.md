# Logo 299 en caracteres

**Objetivo:** fondo PNG de 3024×1964 con el logo 299 en caracteres y, después, un
bucle girando en 3D. Especificación completa: `PROMPT-logo-299.md`.

**Fase actual:** fase 1 terminada, pendiente del OK. La fase 2 necesita
`recursos/logo-299.svg`, que todavía falta.

## Arquitectura
`SVG -> geometria -> escena(ángulo) -> halo -> rejilla -> dibujo -> exportar`

Ya existen `config`, `rejilla`, `dibujo` y `exportar`. Cada módulo se crea en su fase.

## Comandos
- `.venv/bin/python main.py degradado`
- `.venv/bin/python -m pytest`

## Reglas
- Una fase cada vez: tests, mirar la imagen, explicar, un commit y esperar el OK.
- Todo en español sencillo. Funciones antes que clases.
- Ningún número suelto: todo en `logo299/config.py`.
- No subir nada a GitHub ni borrar archivos del usuario sin permiso.

## Decisiones
- El logo está tumbado a propósito: ni ponerlo de pie ni explicarlo.
- Es 3D de verdad; el fondo es el fotograma a 0°.
- El color sale de una sola paleta por brillo: halo hasta 0,27, cuerpo desde 0,42.
- Pendiente (fase 3): aclarar si D = 1600 está en píxeles o en unidades del SVG.
