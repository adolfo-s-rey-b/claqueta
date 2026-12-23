# Cambios

## 0.2.0 (23 de diciembre de 2026)

- Títulos en bloque, y textos que se escriben, llegan borrosos, letra por letra o con eco. Color, ángulo y salida para cualquier texto.
- `bars`, `sticker` y 1 872 emojis, también dentro de los textos.
- Subtítulos `label`, y `quiet` para que un titular los reemplace por un momento.
- `logo` fijo en todo el video, con otro color o escondido en los clips que haga falta.
- Fondos `card` y `shade`, sin importar nada.
- Recuadros con marco, ángulo y alto propio. Más entradas, y salidas aparte.
- `behind` y `cutout`: separan a la persona del fondo, sin tarjeta gráfica ni internet.
- `fit` `blur`, recorridos con `focus_x_to` y `focus_y_to`, `blur`, `look`, y las transiciones `whip` y `up`.
- `fade_in` y `fade_out` para el sonido.
- Una prueba exige que cada campo y cada opción se midan en un video de verdad.
- Si whisper se salta un pedazo con voz, `transcribe` lo vuelve a escuchar. Pasaba al repetir una frase varias veces seguidas.
- `.gitignore` protege también los videos con extensión en mayúsculas, como `.MOV`.

## 0.1.0 (23 de diciembre de 2026)

- Entorno de construcción aislado y reproducible para Rattle.
- `time`: conversión exacta entre cuadros, muestras de audio y milisegundos, demostrada.
- `timeline`: dividir, quitar, abrir hueco y validar pistas, con garantías cuadro por cuadro demostradas.
- `plan`: división en tramos independientes, demostrada.
- Comandos `new`, `import`, `apply`, `show`, `frame`, `render` y `undo`, con render por tramos y mezcla de audio propia.
- Transcripción local con whisper.cpp, con palabras ajustadas a las pausas reales.
- Comandos `transcribe`, `transcript`, `script` y `pauses`; `script` elige la mejor toma de cada frase del guion.
- Fotos, dibujos SVG y videos con transparencia, a pantalla completa o en recuadro.
- Títulos, nombres, cifras que suben, listas, notas, barra de avance y subtítulos que siguen la voz.
- Acercamientos, transiciones, `brand.json` y salida en varios formatos con `--size`.
- `anim`, `captions` y `raster`: animación, reparto de palabras y mezcla de píxeles, demostrados.
- Todo material se convierte a color BT.709 según su norma de origen.
- Volumen final a -14 LUFS, voces parejas, música que baja al hablar, limpieza de ruido y cortes de imagen aparte de la voz.
- Corrección de color, tablas `.cube` e igualación entre tomas.
- Comandos `check`, que busca problemas, y `sheet`, una hoja de cuadros con su hora.
- `level`: la bajada de la música, demostrada.
- Servidor MCP con ocho herramientas, para clientes de la versión 2026-07-28 y anteriores.
- `claqueta spec`, guía de oficio para agentes e instalador sin permisos de administrador.
- Guías para quien pide el video, de instalación y glosario.
- `copy`, para ajustar otro formato aparte. Los textos pueden ir a un lado y no se salen de la pantalla.
- Prueba de viabilidad: Rattle dibuja cuadros y FFmpeg los convierte en video.
