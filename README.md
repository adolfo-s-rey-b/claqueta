# Claqueta

**Un editor de video hecho para que lo use un agente de IA, no una persona.** [English](README.en.md)

Tú pones tus grabaciones, tus fotos, tu guion y tus ideas en una carpeta. Un agente como Claude Code o Codex usa Claqueta
para cortar, ordenar, titular, subtitular y exportar. Si algo no te gusta, se lo dices con tus palabras y lo corrige sin
empezar de cero.

> **Versión temprana.** Funciona de principio a fin. Se prueba con material sintético y se ha usado con una sola grabación de personas
> reales: revisa siempre el video antes de publicarlo.

## Empezar

Necesitas Linux x86-64 con AVX2 y FFmpeg 5.1 o posterior. No hace falta tarjeta gráfica ni ser administrador.

```sh
curl -fsSLO https://github.com/adolfo-s-rey-b/claqueta/releases/latest/download/install.sh
bash install.sh
```

Luego abre tu agente en la carpeta de tus grabaciones y pídele, por ejemplo:

> Haz un video vertical de menos de un minuto con el guion de `guion.txt`, con subtítulos y la foto cuando hablo de ahorrar.

La [guía](docs/es/guia.md) explica cómo pedir un video, cómo corregirlo y cómo grabar mejor. Más detalles en [Cómo instalarla](docs/es/instalacion.md).

![Muestra de títulos, cifras, listas, fotos y subtítulos](docs/imagenes/muestra.jpg)

Cada elemento de la imagen es una línea de JSON sobre un fondo de prueba. Ver [Comandos](docs/es/comandos.md).

## Qué hace

- **Entiende lo que dices.** Transcribe en tu computador, elige la mejor toma de cada frase del guion y quita silencios y errores.
- **Pone la imagen.** Subtítulos que siguen la voz, títulos, cifras que suben, gráficas de barras, emojis, fotos, tu logo y transiciones.
- **Separa a la persona del fondo.** Puede poner una foto o un color detrás de quien habla.
- **Cuida el sonido y el color.** Nivela la voz, baja la música al hablar, quita ruido parejo e iguala tomas.
- **Saca varios formatos** del mismo proyecto: vertical, horizontal y cuadrado.
- **Se revisa.** Le muestra imágenes al agente y le avisa de cortes en mitad de una palabra, textos que no caben o tramos negros.

No genera video ni imágenes con IA, no sigue la cara de forma automática y no publica en redes.

## Ideas principales

- **Tus originales nunca se modifican.** Cada edición queda escrita en un proyecto que se puede deshacer.
- **La edición ocurre en tu computador y sin tarjeta gráfica.** Basta el procesador. El agente, en cambio, envía a su servicio la
  transcripción y los cuadros que mira.
- **El agente puede mirar lo que hizo.** Cada acción devuelve comprobaciones cortas, y hay vistas previas baratas.
- **Los cálculos delicados están demostrados.** Que dividir un clip no cambie la imagen, o que quitar un tramo corra todo lo
  demás exactamente lo debido, no solo se prueba: se demuestra para cualquier caso. Ver [qué está demostrado](docs/PROOFS.md).

## Cuánto tarda

En un computador sin tarjeta gráfica (Intel i7-8700), un agente en una sesión nueva recibió dos tomas con errores, un guion, una foto y una
canción. Entregó dos videos de 28 segundos, vertical y horizontal, en 6 minutos y 11 segundos, contando lo que el agente pensó. Las
tomas eran sintéticas y se midió con la versión 0.1.0.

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
