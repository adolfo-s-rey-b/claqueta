# Cambios

## Sin publicar

- Entorno de construcción aislado y reproducible para Rattle.
- `time`: conversión exacta entre cuadros, muestras de audio y milisegundos, demostrada.
- `timeline`: dividir, quitar, abrir hueco y validar pistas, con garantías cuadro por cuadro demostradas.
- `plan`: división en tramos independientes, demostrada.
- Comandos `new`, `import`, `apply`, `show`, `frame`, `render` y `undo`, con render por tramos y mezcla de audio propia.
- Prueba de viabilidad: Rattle dibuja cuadros y FFmpeg los convierte en video.
