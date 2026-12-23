# Cambios

## Sin publicar

- Entorno de construcción aislado y reproducible para Rattle.
- `time`: conversión exacta entre cuadros, muestras de audio y milisegundos, demostrada.
- `timeline`: dividir, quitar, abrir hueco y validar pistas, con garantías cuadro por cuadro demostradas.
- `plan`: división en tramos independientes, demostrada.
- Comandos `new`, `import`, `apply`, `show`, `frame`, `render` y `undo`, con render por tramos y mezcla de audio propia.
- Transcripción local con whisper.cpp, con palabras ajustadas a las pausas reales.
- Comandos `transcribe`, `transcript`, `script` y `pauses`; `script` elige la mejor toma de cada frase del guion.
- Prueba de viabilidad: Rattle dibuja cuadros y FFmpeg los convierte en video.
