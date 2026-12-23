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

`claqueta spec` muestra esta misma guía y `claqueta help`, el resumen.

`import` da a cada archivo un nombre corto, que aparece en `media`. `show` enseña el material y los clips.

## Ediciones

Una lista JSON. Los tiempos van en segundos y se ajustan al cuadro más cercano. Se aplican en orden, así que después de un `remove` los
tiempos siguientes ya cuentan con el hueco cerrado.

| `op` | Campos | Qué hace |
|---|---|---|
| `append` | `media`, `from`, `to` | Agrega un tramo del original al final |
| `insert` | `at`, `media`, `from`, `to` | Lo mete en `at` y corre lo que sigue |
| `overlay` | `at`, `media`, `from`, `to` | Tapa la imagen; la voz sigue |
| `sound` | `at`, `media`, `from`, `to` | Suma un sonido sin mover nada. Si dura más de 15 s, lo trata como música |
| `remove` | `from`, `to` | Quita ese tramo del video y cierra el hueco |
| `split` | `at` | Divide los clips en ese momento |
| `gap` | `at`, `length` | Abre un hueco negro y en silencio |
| `set` | `at`, `track` y lo que cambie | Ajusta el clip o el texto que hay en ese momento |
| `delete` | `at`, `track` | Quita un apoyo, un sonido o un texto sin mover lo demás |
| `graphic` | `at`, `length`, `kind` | Pone un texto o un dato. Ver abajo |
| `captions` | `style` | Enciende los subtítulos. `none` los quita |
| `logo` | `media` | Deja el logo fijo en todo el video. Con `"show": false` se quita |
| `progress` | `show` | Barra de avance arriba |
| `loudness` | `target` | Volumen final en LUFS. Es -14 si no se indica; `0` lo deja como salga |
| `roll` | `at`, `seconds` | Mueve el corte de la imagen que está en `at`, sin tocar la voz |

`track` es el nombre que da `show`: `video0` es la imagen principal, `video1` los apoyos, `audio1` la música, `graphics0` los textos.

Los clips aceptan, igual que `set`:

- `speed`: de 0.1 a 20. No se puede cambiar después con `set`.
- `fit`: `fill` llena el cuadro y recorta; `fit` muestra todo con bordes negros; `blur`, con la misma imagen borrosa detrás.
- `focus_x` y `focus_y`: qué punto del original queda en el centro del recorte, de 0 a 1. Si la cara está en 0.4, `focus_x` 0.4 la centra y uno
  mayor la deja a la izquierda, con espacio libre a la derecha.
- `zoom` y `zoom_to`: acercamiento al empezar y al terminar, de 1 a 4. Solo `zoom` lo deja quieto.
- `focus_x_to` y `focus_y_to`: a dónde llega el recorte al final del clip. Con `focus_y` 0 y `focus_y_to` 1, una página larga se recorre de
  arriba abajo.
- `blur`: desenfoque, de 0 a 1.
- `look`: `mono` es blanco y negro; `retro` agrega bordes de color y líneas de pantalla; `none` lo quita.
- `cutout`: con `true` deja solo a las personas y vuelve transparente el fondo. Ver abajo.
- `logo`: el logo sobre ese clip. `none` lo esconde, un color lo pinta y `auto` lo deja como en el resto.
- `volume_db`: de -60 a 20.
- `transition`: `cut`, `fade`, `slide`, `up`, `zoom`, `flash` o `whip` (barrido borroso), desde el clip anterior. `transition_seconds` es 0.4 si no se indica.
  No cambia la duración: usa lo grabado antes y después del corte.

## Sonido

El video sale a -14 LUFS, el volumen habitual de las redes, con los picos controlados. Cada clip acepta:

- `even`: lleva la grabación a un volumen común. Viene encendido en la voz y en la música.
- `duck`: baja mientras alguien habla y vuelve en las pausas. Viene encendido en la música, que además empieza en `volume_db` -10.
- `fade_in` y `fade_out`: segundos que tarda el sonido en entrar y en irse. Sirven para que la música no termine de golpe.
- `clean`: quita el ruido parejo, como el de un ventilador. Viene apagado. No quita eco, voces ajenas ni el zumbido eléctrico.

`roll` hace que la imagen cambie antes o después que la voz. Con `"seconds": 0.4` cambia 0,4 s más tarde.

## Color

En todos, 0 no cambia nada:

- `exposure`: luz, de -3 a 3. Uno más es el doble de luz.
- `contrast`, `saturation` y `warmth`: de -1 a 1. `warmth` positivo es más cálido.
- `like`: acerca el color y la luz a los de otro material, por su nombre. Compara el cuadro entero, así que solo sirve entre tomas con el mismo fondo.
- `lut`: una tabla de color `.cube`. La ruta se cuenta desde la carpeta del proyecto. `none` la quita, igual que en `like`.

## Revisar

```sh
claqueta sheet video hoja.jpg --count 24
claqueta sheet video hoja.jpg --media toma-1 --from 60 --to 120
claqueta check video final.mp4
```

`sheet` reúne varios cuadros con su hora: del video editado o, con `--media`, de un original.

`check` devuelve una lista de problemas con su segundo. `error` hay que arreglarlo; `warning` conviene mirarlo. Busca:

- en el proyecto: pantalla negra, cortes en mitad de una palabra, silencios largos, textos que se salen, se cruzan, quedan muy abajo o
  duran poco, y fotos que se agrandan hasta verse borrosas;
- en el video producido, si se indica: tramos negros o quietos, volumen, picos y número de cuadros.

Una lista vacía no quiere decir que el video esté bien editado. Hay que mirarlo.

## Fotos y recuadros

Una foto dura 3 segundos o lo que diga `length`. Sirven JPG, PNG, WebP y SVG. Con `width` el apoyo va en un recuadro; sin él, llena la pantalla.

```json
{"op": "overlay", "media": "grafica", "at": 12, "length": 4, "width": 0.8, "y": 0.35, "radius": 0.05, "enter": "slide"}
```

- `x` y `y` son el centro, de 0 a 1. `radius` redondea las esquinas.
- `height` recorta el recuadro a ese alto. Con `width` 1 y `height` 0.334, tres apoyos en `y` 0.167, 0.5 y 0.833 dividen la pantalla en franjas.
- `border` pone un marco de color y `angle` lo inclina, en grados.
- `enter` es la entrada: `none`, `fade`, `slide`, `rise` (sube), `grow` (crece) o `blur` (llega borroso). `exit` es la salida: `none`, `fade`, `drop`
  (cae) o `slide`.

## Fondos dibujados

`card` y `shade` no se importan: se usan como `media` en `append` y en `overlay`.

```json
{"op": "append", "media": "card", "style": "blocks", "color": "accent", "length": 3}
{"op": "overlay", "media": "shade", "style": "top", "color": "primary", "at": 0, "length": 8}
```

- `card` llena la pantalla de color. `style`: `plain`, `gradient` o `blocks`. Sirve para poner datos, separar temas o cerrar con el logo.
- `shade` oscurece o tiñe un borde para que se lea lo que va encima. `style`: `top` o `bottom`.

## Persona y fondo

- `"behind": true` en un apoyo lo pone detrás de las personas de la imagen principal.
- `"cutout": true` en un clip deja solo a las personas, para ponerlas sobre otra imagen o una tarjeta.

El cálculo se hace en el procesador, sin internet, y se guarda. Funciona mejor de la cintura hacia arriba, con buena luz y un fondo que contraste. Mira
siempre los bordes con `frame`: el pelo, las manos en movimiento y las sillas pueden salir mal.

## Logo

`{"op": "logo", "media": "logo", "x": 0.5, "y": 0.1, "width": 0.34}` lo pone encima de todas las imágenes y debajo de los textos. `color` lo pinta de
un solo color y `none` devuelve los suyos. Si en algún clip no se lee, usa `logo` en ese clip.

## Textos y datos

| `kind` | Campos |
|---|---|
| `title` | `text`. Lo que va entre `*asteriscos*` resalta |
| `note` | `text`, en una etiqueta de color |
| `name` | `text` y `detail`: nombre y cargo |
| `bars` | `text` como título, `items` con los nombres y `values` con sus números. También `decimals`, `prefix` y `suffix`. Resalta el nombre que vaya entre `*asteriscos*`, o el último |
| `sticker` | `text`: un emoji o un dibujo (`cross`, `check`, `arrow`, `circle`, `underline`, `spark`). Con `count` se reparte por la pantalla |
| `number` | `start_value`, `end_value`, `decimals`, `prefix`, `suffix` y `text` como leyenda |
| `list` | `text` como título e `items`, que entran uno por uno |

Todos aceptan:

- `x` y `y` (el centro, de 0 a 1), `size` (1 es normal) y `angle`, en grados.
- `enter`: `none`, `fade`, `pop`, `slide`, `rise` y `blur`. Además, `type` (se escribe con cursor) en `title` y `note`; `wave` (letra por letra) y `echo`
  (una copia gigante que se borra) en `title`; `draw` (se traza) y `rain` (cae) en `sticker`.
- `exit`: `fade`, `none`, `drop` o `slide`.
- `color` y `text_color`: el color del fondo o de lo que resalta, y el de las letras. Van como `#1a2b3c` o con un nombre de la marca: `primary`,
  `accent`, `text` o `ink`.
- `style`: en `title` y `number`, `outline` (contorno), `block` (mayúsculas con sombra dura) o `flat` (sin sombra, para tarjetas). En `list` y `bars`,
  `panel` o `flat`.
- `quiet`: con `true`, los subtítulos se esconden mientras se ve. Sirve cuando un titular dice lo mismo que la voz.

Los textos aceptan emojis.

`captions` acepta `style` (`word` colorea la palabra que suena, `box` la encierra, `label` escribe la frase en una etiqueta, `plain` no
resalta), `y`, `size`, `upper`, `most_words`, `color` y `text_color`. Necesita el material transcrito.

## Marca

Un archivo `brand.json` en la carpeta del proyecto. Todo es opcional:

```json
{"primary": "#14213d", "accent": "#ffd400", "text": "#ffffff", "ink": "#101418",
 "font_strong": "fuentes/Marca-Bold.ttf", "font_soft": "fuentes/Marca-Regular.ttf", "font_title": "fuentes/Marca-Black.ttf"}
```

`font_title` es la de los títulos `block`. El logo se importa como una foto y se pone con `logo`.

## Varios formatos

`frame` y `render` aceptan `--size`. Con `--size 1920x1080` el mismo proyecto sale horizontal, sin cambiarlo.
Los textos que no alcancen a caber donde se pidieron se corren hasta quedar dentro.

Si ese formato necesita ajustes propios, `claqueta copy video video-horizontal --size 1920x1080` crea otro proyecto con las mismas ediciones. No
hay que importar ni transcribir de nuevo.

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
- Los emojis con tono de piel salen amarillos, y no hay emojis de familias.
