# 1. Alcance de la primera versión

**Decisión.** Claqueta edita videos de una persona que habla a cámara, con apoyos, subtítulos animados, títulos y cifras, en vertical y
horizontal. Las decisiones creativas son del agente; el editor le da herramientas exactas y le muestra el resultado.

**Por qué.** Es un tipo de video muy común y se puede hacer bien sin GPU.

**Fuera de la primera versión.** Varias cámaras, micrófono aparte, croma, estabilización, seguimiento automático de rostro, gráficas
complejas, servicios en la nube y publicación automática.

**Módulos.** `script` (guion y repeticiones), `captions` (subtítulos), `anim` (movimiento), `raster` (texto y formas), `plan` (tramos y
órdenes de FFmpeg), `store` (proyecto y deshacer), `sys` (programas y archivos), `cli` y `mcp` (interfaces).
