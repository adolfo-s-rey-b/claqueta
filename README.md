# Claqueta

**Un editor de video hecho para que lo use un agente de IA, no una persona.** [English](README.en.md)

Tú pones tus grabaciones, tus fotos, tu guion y tus ideas en una carpeta. Un agente como Claude Code o Codex usa Claqueta
para cortar, ordenar, titular, subtitular y exportar. Si algo no te gusta, se lo dices con tus palabras y lo corrige sin
empezar de cero.

> **En construcción.** Ya corta, une y exporta videos, transcribe la voz, elige las tomas según el guion y
> pone subtítulos, títulos, cifras y fotos. También nivela el sonido, corrige el color y revisa el resultado. Los agentes la usan desde la terminal
> o por MCP. Falta publicar la primera versión.

![Muestra de títulos, cifras, listas, fotos y subtítulos](docs/imagenes/muestra.jpg)

Cada elemento de la imagen es una línea de JSON sobre un fondo de prueba. Ver [Comandos](docs/es/comandos.md).

## Estado

| Etapa | Qué trae | Estado |
|---|---|---|
| 0. Base | Entorno de construcción, conexión con FFmpeg | Lista |
| 1. Primer video | Importar, cortar, unir y exportar | Lista |
| 2. Edición por texto | Transcripción, silencios, repeticiones, guion | Lista; falta probarla con voz real |
| 3. Imagen | Subtítulos animados, títulos, fotos, formatos | Lista |
| 4. Sonido, color y calidad | Mezcla, volumen, corrección, revisión automática | Lista |
| 5. Agentes | Servidor MCP, guía de oficio, instalador | Lista |
| 6. Versión 0.1.0 | Programa publicado para instalar | Pendiente |

## Ideas principales

- **Tus originales nunca se modifican.** Cada edición queda escrita en un proyecto que se puede deshacer.
- **Todo ocurre en tu computador y sin tarjeta gráfica.** Basta el procesador.
- **El agente puede mirar lo que hizo.** Cada acción devuelve comprobaciones cortas, y hay vistas previas baratas.
- **Los cálculos delicados están demostrados.** Que dividir un clip no cambie la imagen, o que quitar un tramo corra todo lo
  demás exactamente lo debido, no solo se prueba: se demuestra para cualquier caso. Ver [qué está demostrado](docs/PROOFS.md).

## Cuánto tarda

En un computador sin tarjeta gráfica (Intel i7-8700), un agente en una sesión nueva recibió dos tomas con errores, un guion, una foto y una
canción. Entregó dos videos de 28 segundos, vertical y horizontal, en 6 minutos y 11 segundos, contando lo que el agente pensó. Las
tomas eran sintéticas: falta repetirlo con una persona real.

## Sobre Rattle

Claqueta está escrita en [Rattle](https://github.com/anthropics/rattle), un lenguaje que Anthropic publicó el 17 de diciembre
de 2026 como versión de investigación. Sus autores advierten que no tiene mantenimiento ni auditoría de seguridad, que tiene
fallas conocidas y que no debe usarse en producción. Solo funciona en Linux x86-64 con AVX2. Claqueta hereda esos límites:
úsala con videos en los que confíes. El trabajo pesado de video lo hace [FFmpeg](https://ffmpeg.org).

## Documentación

- **[Guía para quien pide el video](docs/es/guia.md)** · [Glosario](docs/es/glosario.md)
- [Cómo instalarla](docs/es/instalacion.md)
- [Guía de oficio que leen los agentes](skills/claqueta/SKILL.md)
- [Comandos](docs/es/comandos.md)
- [Cómo está construida](docs/es/arquitectura.md)
- [Cómo compilarla](docs/es/desarrollo.md)
- [Qué está demostrado y qué no](docs/PROOFS.md)
- [Decisiones y sus motivos](docs/decisions/)
- [Instrucciones para agentes que programan](AGENTS.md) · [Cómo colaborar](CONTRIBUTING.md) · [Cambios](CHANGELOG.md)

## Licencia

[Apache 2.0](LICENSE). Los créditos de terceros están en [NOTICE](NOTICE).
