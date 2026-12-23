# Cambios

## Sin publicar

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
- Prueba de viabilidad: Rattle dibuja cuadros y FFmpeg los convierte en video.
