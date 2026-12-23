# Cómo está construida

```
Agente ── comandos (JSON) o MCP ── núcleo en Rattle ── módulo sys ── FFmpeg, whisper.cpp
```

El núcleo decide y FFmpeg ejecuta. Las partes puras, donde un error desajusta la voz y la imagen, están separadas y demostradas.
Lo que abre programas o archivos queda en un módulo pequeño, porque no se puede demostrar.

| Módulo | Función | Estado |
|---|---|---|
| `crates/time` | Cuadros, muestras y milisegundos exactos | Listo |
| `crates/timeline` | Pistas y clips: dividir, quitar, abrir hueco y validar | Listo |
| `crates/plan` | Partir el video en tramos independientes | Listo |
| `crates/sys` | Abrir FFmpeg y otros programas | Listo |
| `crates/store` | Proyecto, operaciones, historial y deshacer | Listo |
| `crates/render` | Importar, producir tramos, mezclar audio y unir | Listo |
| `crates/script` | Pausas y comparación con el guion | Listo |
| `crates/speech` | Transcribir con whisper.cpp, ubicar palabras y proponer tomas | Listo |
| `crates/anim` | Avance, frenado e interpolación exactos | Listo |
| `crates/captions` | Repartir palabras en grupos que caben | Listo |
| `crates/raster` | Mezclar y escalar filas de píxeles | Listo |
| `crates/draw` | Textos, datos y subtítulos sobre el video | Listo |
| `crates/level` | Cuándo baja y sube la música | Listo |
| `crates/review` | Buscar problemas en el proyecto y en el video | Listo |
| `crates/cli` | Comandos que responden en JSON y servidor MCP | Listo |

## De los originales al video

1. **Importar.** FFmpeg saca una copia de trabajo con cuadros constantes, rotación corregida, color estándar y lado menor de hasta
   1440 píxeles, más el sonido sin comprimir. El original solo se lee.
2. **Editar.** Cada lote de operaciones se aplica entero o no se aplica, y guarda una revisión en `.claqueta/historial`.
3. **Tramos.** El video se corta en cada borde de clip. Cada tramo se produce aparte y se guarda según su contenido; mover un
   clip no obliga a rehacerlo.
4. **Sonido.** Rattle mezcla muestra por muestra, con rampas de 5 ms en los cortes para que no suenen clics. Ver abajo.
5. **Unir.** Los tramos se juntan sin volver a comprimir y se agrega el sonido.

La caché reconoce un original por su ruta, tamaño y fecha, no por su contenido completo.

## Los textos

Cada palabra o tarjeta se dibuja una sola vez, como contorno en SVG, y después solo se mueve, se escala o se desvanece. Rattle pinta la
franja de pantalla que tiene textos y se la pasa a FFmpeg cuadro por cuadro. Si un cuadro es igual al anterior, no se vuelve a pintar.

Los subtítulos no se guardan en el proyecto. Se calculan al producir el video, a partir de las palabras que quedaron en él, así que
cualquier corte los mueve con la voz.

Todas las medidas son relativas al tamaño del video. Por eso el mismo proyecto sale vertical, horizontal o cuadrado.

## El sonido

La mezcla se hace en dos pasadas. En la primera se suman las voces y se mide su volumen cada 10 ms. En la segunda entra la música, que
empieza a bajar 100 ms antes de cada frase y sube despacio al terminar. Luego se mide el volumen de todo el video, se lleva al objetivo y un
limitador recorta los picos. El limitador atrasa el sonido unas muestras; ese atraso se descuenta para no mover la voz.

Para quitar ruido, primero se mide qué tan fuerte es en esa grabación. En una prueba con voz sintética, el ruido parejo bajó 14 dB y la voz
1 dB. Falta medirlo con grabaciones reales.

## De la voz al texto

whisper.cpp escribe lo que oye, pero ubica cada palabra con hasta 0,3 s de retraso. Claqueta mide aparte el volumen cada 10 ms, encuentra
las pausas y pega a ellas el inicio y el final de cada frase. Los cortes caen así en silencio real. El límite entre voz y silencio se ajusta
al ruido de cada grabación; si no hay diferencia clara, no se marcan pausas.

Cuando alguien repite una frase varias veces, whisper.cpp puede saltarse intentos, incluso el bueno. Donde hay voz sin palabras, Claqueta vuelve
a escuchar solo ese pedazo. Aun así puede faltar algo.

El modelo no recibe el guion, para que escriba lo que se dijo y no lo que se debía decir.

## El clip

Un clip guarda dónde empieza en la pista (`start`), cuánto dura (`len`), desde dónde toma el original (`origin`), cuánto consumió
ya (`skip`) y su velocidad (`num / den`). En el cuadro `t` se ve el cuadro `origin + (skip + t - start) * num / den` del original.
Dividir solo cambia `skip`. Por eso es exacto también en cámara lenta o rápida.
