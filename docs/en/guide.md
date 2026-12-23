# Guide

You don't need to know video editing. You ask an agent such as Claude Code or Codex, and it uses Claqueta. The program's messages and the
agent's guide are in Spanish. Agents handle that well, and you can write to them in any language.

## Install

You need x86-64 Linux with AVX2, glibc 2.35 or later, and [FFmpeg](https://ffmpeg.org) 5.1 or later. Ubuntu 24.04 and Debian 12 qualify.
No GPU or root access is needed.

```sh
curl -fsSLO https://github.com/adolfo-s-rey-b/claqueta/releases/latest/download/install.sh
bash install.sh
```

This downloads the program (4 MB) and the speech model (574 MB) and checks the SHA-256 of both. After that, editing works offline.
`--model small` picks a smaller model, `--no-skill` skips the agent guide, and `--uninstall` removes everything except your projects.

The installer adds the [agent guide](../../skills/claqueta/SKILL.md) to Claude Code and Codex when it finds them. For agents with no
terminal, `claqueta mcp` is a stdio MCP server with eight tools. In Codex, raise `tool_timeout_sec`: its default of 60 seconds is too short
to render a video.

## Ask for a video

Put your footage, script, photos and music in one folder, open the agent there and say what you want:

> Make a vertical video under one minute from `script.txt`. Show the 70% figure when I say it, and the piggy bank photo when I talk about
> saving. Fast pace, with captions.

The agent shows a short plan and keeps going. Then ask for changes in plain words, such as "remove the photo at second 20". Only the
affected parts are rendered again.

For better results, repeat the whole sentence after a mistake, stay close to the microphone, and leave room around your face if you want
both vertical and horizontal versions.

## Limits

- It doesn't generate video, voices or images, track faces, replace backgrounds or publish anything.
- Text can't contain emoji, and HEIC photos may need converting to JPG.
- Speech recognition defaults to Spanish. Use `--language en` for English.
- Check captions before publishing: names and acronyms can be wrong.

## Privacy

Editing and transcription run on your computer. The agent is a separate matter: it reads the transcript and looks at frames, and those go
to whichever service you use.
