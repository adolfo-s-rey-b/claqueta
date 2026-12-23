# Cómo compilar Claqueta

Necesitas Linux x86-64 con AVX2, Docker, git, curl, zstd y unos 10 GB libres. No hace falta tarjeta gráfica.

```sh
tools/setup                          # descarga el compilador y las bibliotecas, con huellas fijas
tools/dev --red bazel build //...    # la primera vez necesita internet
tools/dev bazel build //...          # desde entonces, sin internet
```

`tools/dev` ejecuta los comandos en un contenedor sin red ni privilegios, que solo ve este repositorio y la carpeta del compilador.
Se hace así porque nadie ha auditado el compilador. `tools/dev --parar` lo elimina.

## El modelo de voz

`tools/setup` descarga el modelo pequeño para las pruebas. Para editar, `tools/models` baja el grande (574 MB) y comprueba su huella.
`CLAQUETA_MODELS` indica otra carpeta. whisper.cpp ya viene compilado en el contenedor.

## El compilador

Anthropic publica solo el código fuente, y fabricarlo toma horas. `tools/setup` usa un binario fabricado por voluntarios a partir
del código original. Ver [por qué confiar en él](../decisions/0002-compilador.md).
