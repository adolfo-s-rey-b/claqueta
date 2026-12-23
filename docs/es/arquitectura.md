# Cómo está construida

```
Agente ── comandos (JSON) o MCP ── núcleo en Rattle ── módulo sys ── FFmpeg, whisper.cpp
```

El núcleo decide y FFmpeg ejecuta. Las partes puras, donde un error desajusta la voz y la imagen, están separadas y demostradas.
Lo que abre programas o archivos queda en un módulo pequeño, porque no se puede demostrar.

| Módulo | Función | Estado |
|---|---|---|
| `crates/time` | Cuadros, muestras y milisegundos exactos | Listo |
| `crates/timeline` | Pistas y clips | Dividir, quitar, abrir hueco y validar |
| `script`, `captions`, `anim`, `raster`, `plan`, `store`, `sys`, `cli`, `mcp` | Ver el [plan](../decisions/0001-alcance.md) | Pendientes |

## El clip

Un clip guarda dónde empieza en la pista (`start`), cuánto dura (`len`), desde dónde toma el original (`origin`), cuánto consumió
ya (`skip`) y su velocidad (`num / den`). En el cuadro `t` se ve el cuadro `origin + (skip + t - start) * num / den` del original.
Dividir solo cambia `skip`. Por eso es exacto también en cámara lenta o rápida.
