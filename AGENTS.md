# Instrucciones para agentes que programan Claqueta

Esta guía es para trabajar en el código. Para editar videos, lee [`skills/claqueta/SKILL.md`](skills/claqueta/SKILL.md).

## Reglas

- La documentación va en español claro; los nombres del código y los comandos, en inglés.
- Nunca subas videos, audios, transcripciones ni proyectos de nadie. Las pruebas usan material sintético.
- Nada puede exigir una GPU ni conexión a internet para editar.
- Los originales no se modifican. Las rutas van a FFmpeg como argumentos, nunca dentro de un texto de shell.
- No debilites un contrato, ni agregues `proved = False` o axiomas, para que algo pase. Si una meta no cierra, anótala en
  `docs/PROOFS.md` con el motivo.
- No copies código de proyectos sin licencia compatible con Apache 2.0.

## Ciclo

```sh
tools/setup                    # una vez
tools/prove timeline           # demostraciones de un módulo, en segundos
tools/mutate timeline          # introduce errores y exige que se rechacen
tools/dev bazel build //...    # veredicto completo
tools/test                     # pruebas con videos de verdad
tools/package                  # paquete e instalador, en dist/
tools/try-install              # instala ese paquete en una carpeta vacía
```

Lee las guías de `skills/rattle` y `skills/antt` del repositorio de Rattle antes de escribir contratos.
Cada módulo tiene el código en `src/`, lo que promete en `specs/` y por qué se cumple en `proofs/`.
Las promesas para quien edita van en `specs/Laws.antt`. Agrega a `mutations.txt` un error por cada promesa nueva.
En AnTT, `open` es palabra reservada y las líneas `mod` van al inicio del archivo.
