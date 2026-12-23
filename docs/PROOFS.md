# Qué está demostrado y qué no

Una prueba normal revisa unos ejemplos. Una demostración cubre todos los casos posibles, y el compilador la comprueba.

## Demostrado

| Módulo | Promesa | Dónde |
|---|---|---|
| `time` | Un cuadro empieza en la muestra de audio exacta, redondeada hacia abajo desde el inicio, sin errores acumulados | `sample_at` |
| `time` | Dos tramos seguidos de audio no dejan hueco ni se pisan | `samples_between` |
| `timeline` | Dividir un clip no cambia lo que se ve en ningún cuadro, a ninguna velocidad | `split_keeps` |
| `timeline` | Al quitar un tramo, lo anterior queda igual y lo posterior se adelanta justo lo quitado | `remove_before`, `remove_after` |
| `timeline` | Al abrir un hueco, queda vacío y lo posterior se atrasa justo su tamaño | `room_before`, `room_inside`, `room_after` |
| `timeline` | Una pista aceptada por `is_valid` está en orden, sin clips vacíos ni encimados, y cabe en los topes | `valid`, `valid_fits` |
| `timeline` | El cuadro del original que se pide a FFmpeg es justo el que dice la especificación | `source_frame` |
| `plan` | Los tramos cubren todo el video una sola vez, sin huecos ni repeticiones | `pieces` (`Tiles`) |
| `plan` | Ningún borde de clip cae dentro de un tramo, así que cada tramo muestra siempre lo mismo | `pieces` (`Whole`) |
| `script` | Las pausas van en orden, no se tocan y ninguna es más corta que lo pedido | `pauses_ordered` |
| `script` | Todo lo que cae dentro de una pausa está en silencio, según el límite de volumen elegido | `pauses_quiet` |
| `script` | Al comparar con el guion, ninguna toma cuesta más que el guion entero ni empieza después de terminar | `step_bounded` |
| `anim` | Una cifra o un movimiento empieza y termina exactamente en los valores pedidos, y nunca se sale de ellos | `mix_start`, `mix_end`, `mix_up`, `mix_down` |
| `captions` | Los grupos de subtítulos muestran todas las palabras, una vez y en orden | `group` (`Tiles`) |
| `captions` | Ningún grupo pasa del ancho ni del número de palabras; solo una palabra suelta puede ser más ancha | `group` (`Fits`) |
| `raster` | Pintar una fila nunca lee ni escribe fuera de ella, y ningún color se desborda | `blend_row`, `scale_row`, `straighten` |
| `raster` | Lo transparente no cambia el fondo y lo opaco lo tapa por completo | `over_clear`, `over_solid` |
| `level` | La música nunca sube del volumen completo ni baja más de lo pedido, y cambia de a poco, sin saltos | `duck` |

Estos módulos además terminan siempre, no fallan y no acceden a memoria ajena. Aplicar la misma operación a la pista de imagen y a
la de voz las mueve igual, por lo que no se desfasan. Eso se sigue de los teoremas, pero aún no hay uno que lo diga para un proyecto entero.

## Cómo se vigila

`tools/mutate` introduce errores a propósito en una copia del código, y exige que las demostraciones los rechacen.

## No demostrado

- `store`, `render` y `cli`: leen el proyecto, eligen el clip visible y arman las órdenes. Antes de llamar a una función demostrada
  revisan lo que ella supone, pero nadie demuestra que lo hagan bien. Lo cubren las pruebas de `tests/`.
- `script`: que la comparación encuentre siempre la toma con menos diferencias, y que no se salte ninguna pausa. La primera pide
  razonar sobre todas las formas de alinear dos textos. Ambas se revisan con ejemplos.
- `speech`: el límite de volumen de cada grabación, los tiempos de cada palabra y la elección de tomas. Son criterios, no verdades.
- `review`: que `check` encuentre todos los problemas. Sus límites, como el tiempo para leer un texto, son criterios.
- `draw`: el aspecto de cada elemento y dónde queda. Se compara con imágenes de referencia revisadas a ojo. Girar, desenfocar y escribir letra por letra
  tampoco tienen demostración; solo la mezcla final de cada fila.
- `person`: que la silueta sea la de la persona. Es una red entrenada, no una regla: a veces falla en el pelo o en las manos.
- Todo lo que toca FFmpeg, archivos o procesos: Rattle no puede razonar sobre programas ajenos.
- `rattle-libs` (JSON y procesos), que se compila sin demostraciones.
- El compilador mismo y la traducción inicial del código. Ver el
  [modelo de amenazas de Rattle](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md).
- Que un video quede bonito.

Los límites actuales son 8 388 608 cuadros por pista (más de 38 horas a 60 cuadros por segundo).
