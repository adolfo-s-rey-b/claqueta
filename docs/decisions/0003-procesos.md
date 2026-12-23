# 3. Cómo se abre FFmpeg

**Problema.** La biblioteca estándar de Rattle no puede iniciar otros programas.

**Decisión.** Usar `rattle_process` de `johnpyp/rattle-libs`, que llama a la biblioteca de C del sistema.

**Comprobado.** `spikes/pipe` lee un trabajo en JSON, dibuja 90 cuadros de 1280x720 en Rattle y los envía a FFmpeg por una tubería.
`ffprobe` contó los 90 cuadros en el video resultante.

**Consecuencia.** El programa final queda enlazado a la biblioteca de C del sistema, y esa parte no puede demostrarse.
