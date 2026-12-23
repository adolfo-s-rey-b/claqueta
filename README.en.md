# Claqueta

**A video editor built to be used by an AI agent, not by a person.** [Español](README.md)

Put your footage, photos, script and ideas in a folder. An agent such as Claude Code or Codex uses Claqueta to cut, order,
title, caption and export. If you don't like something, say so in plain words and it fixes that without starting over.

> **Early release.** It works end to end. Tests use synthetic media, and it has been used on a single recording of real people: always review the
> video before you publish it.

You need x86-64 Linux with AVX2 and FFmpeg 5.1 or later. No GPU or root access is needed.

```sh
curl -fsSLO https://github.com/adolfo-s-rey-b/claqueta/releases/latest/download/install.sh
bash install.sh
```

Then open your agent in the folder with your footage and ask for the video. See the [guide](docs/en/guide.md) and the
[reference](docs/en/reference.md).

It transcribes speech locally, picks the best take of each script line, removes silences and mistakes, adds captions, titles, figures, bar
charts, emoji, photos and your logo, puts images behind the speaker, levels sound, ducks music, corrects color, and outputs vertical, horizontal and square versions of one project.

![Sample titles, figures, lists, photos and captions](docs/imagenes/muestra.jpg)

- **Originals are never modified.** Edits live in a project file that can be undone.
- **Editing runs locally on the CPU.** No GPU is needed. The agent does send the transcript and the frames it looks at to its own service.
- **The agent can see what it did**, through short checks and cheap previews.
- **The delicate arithmetic is proved**, not only tested. See [what is proved](docs/PROOFS.md).

Claqueta is written in [Rattle](https://github.com/anthropics/rattle), a language that Anthropic released on 17 December 2026 as
a research preview: unmaintained, not security audited, with known holes, and not meant for production. It only targets x86-64
Linux with AVX2. Claqueta inherits those limits, so use it on media that you trust. [FFmpeg](https://ffmpeg.org) decodes and encodes.

To build it, run `tools/setup` and then `tools/dev --red bazel build //...`. You need Docker, git, curl and zstd.

Licensed under [Apache 2.0](LICENSE). Third-party credits are in [NOTICE](NOTICE).
