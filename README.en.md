# Claqueta

**A video editor built to be used by an AI agent, not by a person.** [Español](README.md)

Put your footage, photos, script and ideas in a folder. An agent such as Claude Code or Codex uses Claqueta to cut, order,
title, caption and export. If you don't like something, say so in plain words and it fixes that without starting over.

> **Work in progress.** It cuts, joins and exports video, transcribes speech, picks takes by comparing them with the script, and
> adds captions, titles, figures and photos. It also levels audio, corrects color and checks the result. Agents can use it from the terminal or over MCP. The first release is not out yet. See the [status table](README.md#estado).

![Sample titles, figures, lists, photos and captions](docs/imagenes/muestra.jpg)

- **Originals are never modified.** Edits live in a project file that can be undone.
- **Everything runs locally on the CPU.** No GPU is needed.
- **The agent can see what it did**, through short checks and cheap previews.
- **The delicate arithmetic is proved**, not only tested. See [what is proved](docs/PROOFS.md).

Claqueta is written in [Rattle](https://github.com/anthropics/rattle), a language that Anthropic released on 17 December 2026 as
a research preview: unmaintained, not security audited, with known holes, and not meant for production. It only targets x86-64
Linux with AVX2. Claqueta inherits those limits, so use it on media that you trust. [FFmpeg](https://ffmpeg.org) decodes and encodes.

See the [guide](docs/en/guide.md) and the [reference](docs/en/reference.md).

To build it, run `tools/setup` and then `tools/dev --red bazel build //...`. You need Docker, git, curl and zstd.

Licensed under [Apache 2.0](LICENSE). Third-party credits are in [NOTICE](NOTICE).
