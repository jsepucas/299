# Proyecto: logo 299 en caracteres (fondo de pantalla y, después, giro en 3D)

Vas a ayudarme a construir bien un proyecto de Python que dibuja mi logo personal, el número 299, con caracteres de teclado. Ya tengo una versión hecha más o menos: quiero ordenarla y rehacer lo que haga falta.

**Antes de escribir código:** lee este documento entero, revisa lo que hay en la carpeta y enséñame un plan. No crees, muevas ni borres nada hasta que te diga que sí.

## 1. Qué quiero conseguir

1. **Ahora:** un fondo de pantalla en PNG para mi MacBook Pro de 14", a 3024×1964, con el 299 en caracteres, volumen y halo.
2. **Después:** una animación en bucle del mismo logo girando sobre su eje vertical, como un objeto tirado en el suelo de Minecraft, pero en 3D de verdad.

El logo está **tumbado a propósito**: hay que girar la cabeza para leer 299. Es discreto y debe seguir siéndolo. No lo pongas de pie ni añadas texto que lo explique.

## 2. Sobre mí

- Estudio Ingeniería Informática, sé Python básico y uso VS Code en macOS.
- Quiero entender el proyecto, no solo tenerlo. Explícame el porqué de cada fase en español sencillo.
- Nombres, comentarios y mensajes en español.

## 3. Archivos de partida

Búscalos en la carpeta. Si falta alguno, dímelo y no te lo inventes.

- `logo-299.svg`: el logo en línea. **Es la fuente de verdad de la forma.**
- `fondo-299-prueba.png`: prueba técnica del aspecto que busco. Orienta, no hay que copiarla píxel a píxel.
- `paso1_rejilla.py`: primer ejercicio, solo la rejilla con un degradado.
- Lo que yo haya escrito por mi cuenta. Revísalo y dime qué se aprovecha y qué no.

Estilo que mezclamos:
- **Fondo ASCII de una planta:** celdas pequeñas, caracteres con más tinta donde hay más luz, negrita en lo más claro y un resplandor suave.
- **Flores 3D hechas con código:** objetos creados con miles de puntos, con volumen y bordes que brillan.

## 4. Decisiones ya tomadas

- El logo es un **objeto 3D** desde el principio. El fondo es el fotograma a 0° y la animación usa el mismo código cambiando el ángulo. Nada de fingir el volumen en 2D.
- Uso la versión en **línea**, no la de barras.
- El dibujo final es una rejilla de caracteres de verdad, no un filtro sobre una imagen.
- PNG a resolución nativa. Nunca se escala la imagen después de dibujar las letras.
- Si crees que alguna decisión es un error, dímelo con el motivo antes de cambiarla.

## 5. Arquitectura

```
logo-299/
├── CLAUDE.md            # resumen del proyecto y reglas, para futuras sesiones
├── README.md            # qué es y cómo se usa
├── requirements.txt
├── .gitignore           # .venv, salida, __pycache__
├── main.py              # comandos: fondo, giro
├── recursos/            # logo-299.svg y referencias
├── logo299/
│   ├── config.py        # todos los valores ajustables, en un dataclass
│   ├── geometria.py     # SVG -> línea central -> tubo de puntos con normales
│   ├── escena.py        # giro, perspectiva, luz y profundidad
│   ├── halo.py          # brillo fuera del logo
│   ├── rejilla.py       # mapa de luz -> brillo por celda
│   ├── dibujo.py        # brillo -> carácter, color, fuente y resplandor
│   └── exportar.py      # PNG ahora; vídeo y GIF después
├── tests/
└── salida/
```

Flujo de datos:

```
SVG -> geometria -> escena(ángulo) -> halo -> rejilla -> dibujo -> exportar
```

Reglas de la arquitectura:
- Cada módulo hace una sola cosa y se puede probar por separado.
- `geometria` se calcula una vez. Solo lo que va desde `escena` depende del ángulo.
- Una función central, `crear_fotograma(angulo, config)`, devuelve la imagen. El fondo y la animación la usan igual.
- Ningún número suelto en los módulos: todo sale de `config.py`.
- Funciones sencillas antes que clases. No añadas capas "por si acaso".

Dependencias: `numpy`, `scipy`, `pillow`, `svgpathtools`, y `pytest` para los tests. Para exportar vídeo, `imageio-ffmpeg`, solo cuando lleguemos a esa fase. Usa un entorno virtual `.venv`.

## 6. Cómo funciona cada parte

Los valores de esta sección están probados en un prototipo. Úsalos como punto de partida.

**Geometría**
- Lee el SVG con `svgpathtools`. Son 3 trazados con 9 segmentos (arcos y rectas).
- Recorre cada segmento con un paso de 0,5 unidades y guarda posición y tangente.
- Centra el logo usando la caja de la línea central. El centro sale cerca de (440,15, 100,10).
- Crea el tubo con un anillo de 128 puntos por posición: normal = cos(a)·n + sin(a)·z, siendo n la perpendicular en el plano y z el eje hacia la cámara.
- Radio del tubo: 11 unidades. El trazo original tiene 7,5 de radio. Lo engordo para que quepa el volumen.

**Escena**
- Escala: 2,9 px por unidad.
- Giro sobre el eje vertical (Y), aplicado a puntos y normales.
- Perspectiva: k = D / (D − z), con D = 1600.
- Mapa de luz interno con píxeles de q = 2 px de lado, es decir, 1512×982.
- Dirección de la luz: (−0,45, −0,75, 0,5) normalizada. En la imagen, Y crece hacia abajo.
- Con d = normal · luz: brillo = 0,47 + 0,38·max(d,0) + 0,35·max(d,0)^10 + 0,10·max(−d,0), limitado entre 0 y 1.
- Profundidad: si varios puntos caen en el mismo píxel, gana el más cercano a la cámara.

**Halo**
- Fuera del logo, brillo = 0,27 · exp(−distancia / 47), con la distancia al borde en px (`scipy.ndimage.distance_transform_edt`).
- Se calcula sobre la silueta ya proyectada, así funciona en cualquier ángulo.

**Rejilla**
- Celda de 8×14 px: 378 columnas × 140 filas. Sobran 4 px de alto, 2 arriba y 2 abajo.
- El brillo de la celda es la media de sus píxeles del mapa de luz. El tamaño de celda y los márgenes deben ser múltiplos de q.

**Dibujo**
- Fuente: Menlo, tamaño 13, en `/System/Library/Fonts/Menlo.ttc` (índice 0 normal, 1 negrita). Comprueba que carga. Debe ser fácil de cambiar en `config.py`.
- Caracteres, de menos a más tinta, empezando por un espacio:
  ```
   .'`,:;!i~-_+?][}{1)(|/tfjrxnuvczXYUJCLQOZmwqpdbkhaoMWB
  ```
  Comprueba el orden midiendo la tinta real de cada uno con la fuente elegida.
- Posición en la lista: brillo^0,9 × número de caracteres.
- Celdas con brillo menor de 0,03: vacías. Negrita a partir de 0,62.
- Variación de ±0,05 por celda para que no se repitan letras. Es una matriz **fija**, creada una sola vez con semilla 299 y ligada a la posición de la celda. Si cambiara en cada fotograma, la animación parpadearía.
- Resplandor: copia desenfocada (radio 14 px), se le resta el fondo y se suma al 45 %.

**Colores**, interpolados de oscuro a claro:

| Zona | Colores |
|---|---|
| Fondo | `#080616` |
| Halo | `#1A1953`, `#162E93`, `#2F2FE4` |
| Cuerpo | `#7B2CBF`, `#9D4EDD`, `#C77DFF` |
| Brillo | `#E0AAFF` |

## 7. Errores que ya conocemos

- **Huecos en el tubo:** con 40 puntos por anillo, un 32 % de la superficie quedaba vacía y el logo salía apagado. Con 128 baja a un 0,2 % como mucho, redondeando. Regla: la separación entre puntos, en pantalla y a 0°, debe ser menor que 0,8·q. Si cambias la escala, el radio o q, recalcula cuántos puntos hacen falta.
- **Trazo plano:** convertir el SVG directamente a caracteres da una silueta llena de `B`. El volumen tiene que salir de la luz.
- **Azul poco visible:** `#2F2FE4` solo tiene un contraste de 2,5 a 1 con el fondo. Sirve para el halo, no para el cuerpo.
- **Logo de canto:** a 90° queda como una columna estrecha. Es normal, no lo "arregles".

## 8. Fases

Haz **una fase cada vez**. Al terminar cada una: ejecuta los tests, abre la imagen generada y mírala tú, explícame qué has hecho y para. Espera mi OK antes de seguir.

- **Fase 0. Revisión y plan.** Qué hay en la carpeta, qué se aprovecha y qué cambiarías. Sin tocar nada.
- **Fase 1. Base.** Estructura, `.venv`, `config.py`, `CLAUDE.md`, git y la rejilla con un degradado.
- **Fase 2. Geometría.** Del SVG al tubo. Imagen de control con la línea central sobre el SVG original.
- **Fase 3. Luz.** Giro, perspectiva, luz y profundidad. Mapas de luz en gris a 0°, 40°, 70° y 90°.
- **Fase 4. Caracteres.** Halo, rejilla, dibujo, color y resplandor. Primer fondo completo.
- **Fase 5. Diseño.** Me enseñas variantes pequeñas y yo elijo: grosor, tamaño de letra, posición, halo, intensidad. No cierres el diseño por tu cuenta.
- **Fase 6. Fondo final.** `python main.py fondo` genera el PNG definitivo.
- **Fase 7. Giro.** No la empieces hasta que te lo pida. Una vuelta de unos 6 s a 30 fps (180 fotogramas, 2° cada uno), en MP4 y GIF. Opcional y apagado por defecto: un balanceo vertical suave, con dos subidas y bajadas por vuelta para que el bucle cierre.

## 9. Cómo sabremos que está bien

Conviértelo en tests cuando se pueda:

- El PNG mide exactamente 3024×1964.
- La línea central calculada coincide con la del SVG.
- Los huecos dentro del tubo son menos del 1 % a 0°, 60° y 90°. Se miden comparando la silueta con su cierre morfológico (`binary_closing`, 3 iteraciones).
- El halo nunca brilla más que el cuerpo del logo.
- Dos ejecuciones con la misma configuración dan la misma imagen.
- El ángulo se reduce con módulo 360, así que 0° y 360° dan el mismo fotograma. El vídeo no repite ese fotograma al final.
- El logo no se corta en ningún ángulo.
- Un fotograma completo tarda unos pocos segundos como mucho.

Los tests no juzgan si queda bonito. Eso lo decido yo mirando la imagen.

## 10. Reglas de trabajo

- Trabaja solo dentro de esta carpeta. Pregunta antes de instalar algo fuera de `.venv` o de borrar archivos míos.
- Un commit por fase, con un mensaje claro. No subas nada a GitHub salvo que te lo pida.
- Si algo falla, dime qué ha pasado y la causa. No escondas errores ni cambies un test para que pase.
- Si dudas entre dos opciones que cambian el resultado visual, enséñame las dos.
- Mantén `CLAUDE.md` corto y al día: objetivo, arquitectura, comandos, decisiones y fase actual.

**Empieza ahora por la fase 0.**
