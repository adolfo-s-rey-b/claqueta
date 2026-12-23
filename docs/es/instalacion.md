# Cómo instalar Claqueta

Necesitas Linux x86-64 con AVX2 y glibc 2.35 o posterior, y [FFmpeg](https://ffmpeg.org) 5.1 o posterior. Sirven, por ejemplo, Ubuntu 24.04 y
Debian 12. Ubuntu 22.04 trae un FFmpeg más viejo. No hace falta tarjeta gráfica ni ser administrador.

```sh
curl -fsSLO https://github.com/adolfo-s-rey-b/claqueta/releases/latest/download/install.sh
bash install.sh
```

Descarga el programa (4 MB) y el modelo de voz (574 MB), y comprueba la huella de ambos. Después de eso, editar no necesita internet.

| Opción | Qué hace |
|---|---|
| `--model small` | Usa el modelo de voz pequeño (190 MB), más rápido y con más errores |
| `--model none` | No descarga ningún modelo |
| `--no-skill` | No instala la guía para agentes |
| `--uninstall` | Quita el programa, los modelos y la guía. Tus proyectos quedan |

Todo queda en `~/.local/share/claqueta`, con un acceso en `~/.local/bin/claqueta`.

## Los agentes

El instalador agrega la [guía de oficio](../../skills/claqueta/SKILL.md) a los agentes que encuentre: Claude Code (`~/.claude/skills`) y Codex
(`~/.agents/skills`). Con eso basta, porque ambos pueden usar la terminal. Abre una sesión nueva para que la lean.

## MCP

Para un agente sin terminal, `claqueta mcp` es un servidor MCP por entrada y salida estándar, con ocho herramientas: `open`, `transcribe`,
`transcript`, `suggest`, `edit`, `look`, `check` y `render`.

En Claude Code:

```sh
claude mcp add claqueta -- claqueta mcp
```

En Codex, en `~/.codex/config.toml`. El límite normal es de 60 segundos por herramienta, muy poco para producir un video:

```toml
[mcp_servers.claqueta]
command = "claqueta"
args = ["mcp"]
tool_timeout_sec = 3600
```

El servidor puede leer y escribir donde pueda tu usuario. Conéctalo solo a agentes en los que confíes.
