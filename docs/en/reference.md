# Reference

`claqueta help` lists the commands and `claqueta spec` prints the [full format](../es/comandos.md), in Spanish. This page is a summary.
Every command prints one JSON object. On failure it has `"ok": false` and an `error`, and the exit code is 1.

| Command | What it does |
|---|---|
| `new`, `import`, `show` | Create a project, add media, list media and clips |
| `transcribe`, `transcript` | Turn speech into timed words; read them for a source or for the edited video |
| `script`, `pauses` | Propose edits: the best take for each script line, or cuts for long silences |
| `apply`, `undo` | Apply a JSON list of edits, all or none; go back one revision |
| `frame`, `sheet`, `check` | Look at one frame or a contact sheet with timestamps; find problems |
| `render` | Produce the video. `--draft` is quick and small; `--size` outputs another format |
| `mcp` | Serve the same functions over MCP |

| Edit | Effect |
|---|---|
| `append`, `insert` | Add a stretch of a source at the end, or in the middle |
| `overlay`, `sound` | Cover the picture while the voice continues; add a sound |
| `remove`, `split`, `gap` | Cut and close the hole; split; open a hole |
| `roll` | Move a picture cut without touching the audio |
| `graphic` | Add a `title`, `note`, `name`, `number`, `list`, `bars` chart or `sticker` (emoji or hand-drawn shape) |
| `captions`, `logo`, `progress`, `loudness` | Turn on captions, a fixed logo or the progress bar; set the final loudness |
| `set`, `delete` | Change or remove what is on a track at a given time |

Times are in seconds and snap to the nearest frame. Positions and widths go from 0 to 1.

Clips can pan, zoom, blur, tilt, take a border or a retro look, and cut the person out of the background (`cutout`), or place an overlay
behind them (`behind`). That runs on the CPU, offline. `card` and `shade` are built-in color backgrounds: use them as `media`, no import needed.

## How it is built

The core is written in Rattle and decides everything. FFmpeg decodes and encodes, and whisper.cpp transcribes. The video is split at every
clip edge into pieces that are rendered and cached separately, so a change only redoes the pieces it touches. Text is drawn in Rattle and
piped to FFmpeg. Audio is mixed in one pass over the whole video, so joins don't click.

The parts where a mistake would push sound and picture apart, or read memory out of bounds, are proved for every input. The rest is
covered by tests with synthetic video. [PROOFS.md](../PROOFS.md) (in Spanish) lists what is proved and what is not.
