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
| `set` | `at` y lo que cambie | Ajusta el clip que suena o se ve en ese momento |

`append`, `insert`, `overlay` y `sound` aceptan `speed` (de 0.1 a 20). También aceptan, igual que `set`:

- `fit`: `fill` llena el cuadro y recorta; `fit` muestra todo con bordes.
- `focus_x` y `focus_y`: qué parte conservar al recortar, de 0 a 1.
- `volume_db`: de -60 a 20.

## Límites actuales

`set` cambia el primer clip que encuentra en ese momento, empezando por la pista principal. Aún no se pueden importar fotos.
