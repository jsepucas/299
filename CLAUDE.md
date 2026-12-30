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
- `.venv/bin/python main.py previa` (`--angulo 45`, `--giro`, `--control degradado|geometria`)
- `.venv/bin/python main.py guardar fondo|giro|gif` (`--nombre otro`)
- Los dos aceptan los mismos ajustes, definidos una sola vez en `AJUSTES` (`main.py`).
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
- Probar y guardar van separados: la previa nunca crea archivos en el proyecto.
- La previa usa `pygame-ce` porque el Python de Homebrew no trae `tkinter`.
- La previa del giro y el GIF usan `version_pequena(config)`: lienzo de la mitad,
  dibujado aparte. Solo la ventana reduce la imagen para que quepa; lo guardado, nunca.
- `guardar` pregunta antes de sobrescribir y escribe primero en la carpeta temporal.
- `ajustar_densidad` añade puntos si el logo es más grande o grueso, para evitar huecos.
- El usuario cambia valores de `config.py`: los tests no deben depender de ellos.
