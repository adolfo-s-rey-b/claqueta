# Comandos

Cada orden responde con un JSON. Si algo sale mal, trae `"ok": false`, el motivo en `error` y el programa termina con código 1.

```sh
claqueta new video --size 1080x1920 --fps 30
claqueta import video toma-1.mp4 musica.mp3
claqueta apply video ediciones.json
claqueta frame video 3.5 cuadro.png
claqueta render video borrador.mp4 --draft
claqueta render video final.mp4
claqueta undo video
```

`import` da a cada archivo un nombre corto, que aparece en `media`. `show` enseña el material y los clips.

## Ediciones

Una lista JSON. Los tiempos van en segundos y se ajustan al cuadro más cercano. Se aplican en orden, así que después de un `remove` los
tiempos siguientes ya cuentan con el hueco cerrado.

| `op` | Campos | Qué hace |
|---|---|---|
| `append` | `media`, `from`, `to` | Agrega un tramo del original al final |
| `insert` | `at`, `media`, `from`, `to` | Lo mete en `at` y corre lo que sigue |
| `overlay` | `at`, `media`, `from`, `to` | Tapa la imagen; la voz sigue |
| `sound` | `at`, `media`, `from`, `to` | Suma un sonido sin mover nada |
| `remove` | `from`, `to` | Quita ese tramo del video y cierra el hueco |
| `split` | `at` | Divide los clips en ese momento |
| `gap` | `at`, `length` | Abre un hueco negro y en silencio |
| `set` | `at`, `track` y lo que cambie | Ajusta el clip o el texto que hay en ese momento |
| `delete` | `at`, `track` | Quita un apoyo, un sonido o un texto sin mover lo demás |
| `graphic` | `at`, `length`, `kind` | Pone un texto o un dato. Ver abajo |
| `captions` | `style` | Enciende los subtítulos. `none` los quita |
| `progress` | `show` | Barra de avance arriba |

`track` es el nombre que da `show`: `video0` es la imagen principal, `video1` los apoyos, `audio1` la música, `graphics0` los textos.

Los clips aceptan, igual que `set`:

- `speed`: de 0.1 a 20. No se puede cambiar después con `set`.
- `fit`: `fill` llena el cuadro y recorta; `fit` muestra todo con bordes.
- `focus_x` y `focus_y`: qué parte conservar al recortar, de 0 a 1.
- `zoom` y `zoom_to`: acercamiento al empezar y al terminar, de 1 a 4. Solo `zoom` lo deja quieto.
- `volume_db`: de -60 a 20.
- `transition`: `cut`, `fade`, `slide`, `zoom` o `flash`, desde el clip anterior. `transition_seconds` es 0.4 si no se indica.
  No cambia la duración: usa lo grabado antes y después del corte.

## Fotos y recuadros

Una foto dura 3 segundos o lo que diga `length`. Sirven JPG, PNG, WebP y SVG. Con `width` el apoyo va en un recuadro; sin él, llena la pantalla.

```json
{"op": "overlay", "media": "grafica", "at": 12, "length": 4, "width": 0.8, "y": 0.35, "radius": 0.05, "enter": "slide"}
```

`x` y `y` son el centro, de 0 a 1. `radius` redondea las esquinas. `enter` puede ser `none`, `fade` o `slide`.

## Textos y datos

| `kind` | Campos |
|---|---|
| `title` | `text`. Lo que va entre `*asteriscos*` resalta |
| `note` | `text`, en una etiqueta de color |
| `name` | `text` y `detail`: nombre y cargo |
| `number` | `start_value`, `end_value`, `decimals`, `prefix`, `suffix` y `text` como leyenda |
| `list` | `text` como título e `items`, que entran uno por uno |

Todos aceptan `y` (altura del centro), `size` (1 es normal) y `enter` (`pop`, `fade`, `slide`, `none`).

`captions` acepta `style` (`word` colorea la palabra que suena, `box` la encierra, `plain` no resalta), `y`, `size`, `upper` y
`most_words`. Necesita el material transcrito.

## Marca

Un archivo `brand.json` en la carpeta del proyecto. Todo es opcional:

```json
{"primary": "#14213d", "accent": "#ffd400", "text": "#ffffff", "ink": "#101418",
 "font_strong": "fuentes/Marca-Bold.ttf", "font_soft": "fuentes/Marca-Regular.ttf"}
```

El logo se importa como una foto y se pone con `overlay`.

## Varios formatos

`frame` y `render` aceptan `--size`. Con `--size 1920x1080` el mismo proyecto sale horizontal, sin cambiarlo.

## Editar por lo que se dice

```sh
claqueta transcribe video                 # todo el material con imagen y sonido
claqueta transcript video toma-1          # frases, repeticiones y muletillas de un original
claqueta script video guion.txt           # qué toma usar para cada frase del guion
claqueta transcript video                 # lo que se oye en el video ya editado
claqueta pauses video --min 0.5 --keep 0.2
```

- `transcribe` usa el modelo `turbo`. `--model small` es más rápido y se equivoca más. `--language` es `es` si no se indica.
- La transcripción queda en `.claqueta/voz/`. Ahí se corrige una palabra mal oída; volver a transcribir borra la corrección.
- `script` busca cada frase en todo el material. Para cada una muestra las tomas, cuántas palabras cambian (`changes`) y la elegida
  (`chosen`): la más fiel, y entre iguales, la última. `missing` son las frases sin grabar; `extra`, lo que se dijo fuera del guion.
- En el guion se saltan los títulos con `#` y las indicaciones entre `[corchetes]`.
- `script` y `pauses` no cambian el video. Devuelven `edits`, una lista lista para `apply` que se puede ajustar antes.

## Límites actuales

- Sin `track`, `set` cambia lo primero que encuentra en ese momento, empezando por la imagen principal.
- Las fotos HEIC del iPhone pueden no abrir, según la versión de FFmpeg. En ese caso hay que convertirlas a JPG.
- Los textos no aceptan emojis.
