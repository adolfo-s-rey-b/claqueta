"""Material sintetico. Cada cuadro lleva su numero en 12 franjas blancas o negras, y cada segundo un pitido."""
import json, math, os, pathlib, struct, subprocess

ROOT = pathlib.Path(__file__).parents[1]
BIN = pathlib.Path(os.environ.get("CLAQUETA_BIN", ROOT / "bazel-bin/crates/cli/claqueta"))
BITS = 12
RATE = 48000


def ff(*args, **kw):
    return subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", *map(str, args)], check=True, capture_output=True, **kw)


def numbered(path, frames, fps="30", size=(384, 216), first=0, sound=True, extra=()):
    """Un video cuyo cuadro n muestra el numero first + n. Suena un tono de 50 ms al inicio de cada segundo."""
    w, h = size
    raw = bytearray()
    for n in range(first, first + frames):
        row = b"".join(bytes([235 if n >> b & 1 else 16]) * (w // BITS) for b in range(BITS))
        raw += row.ljust(w, b"\x10") * h
    num, den = (map(int, fps.split("/")) if "/" in fps else (int(fps), 1))
    total = frames * RATE * den // num
    pcm = b"".join(struct.pack("<h", int(12000 * math.sin(2 * math.pi * 1000 * i / RATE)) if i % RATE < RATE // 20 else 0)
                   for i in range(total))
    tmp = pathlib.Path(str(path) + ".pcm"); tmp.write_bytes(pcm)
    audio = ["-f", "s16le", "-ar", RATE, "-ac", 1, "-i", tmp] if sound else []
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, audio), "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{w}x{h}", "-r", fps,
                    "-i", "pipe:0", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "12",
                    *map(str, extra), str(path)], input=bytes(raw), check=True, capture_output=True)
    tmp.unlink()
    return path


def numbers(path):
    """El numero que se ve en cada cuadro de un video. Un cuadro negro da 0."""
    out = ff("-i", path, "-vf", f"scale={BITS * 8}:8:flags=area,format=gray", "-fps_mode", "passthrough", "-f", "rawvideo", "-").stdout
    one = BITS * 8 * 8
    seen = []
    for f in range(len(out) // one):
        row = out[f * one + BITS * 8 * 4:]
        seen.append(sum((row[b * 8 + 4] > 125) << b for b in range(BITS)))
    return seen


def beeps(path):
    """Las muestras en que empieza cada pitido."""
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(RATE), "-f", "s16le", "-"],
                         check=True, capture_output=True).stdout
    data = struct.unpack(f"<{len(pcm) // 2}h", pcm)
    starts, quiet = [], RATE
    for i, x in enumerate(data):
        if abs(x) > 2500:
            if quiet > 480:
                starts.append(i)
            quiet = 0
        else:
            quiet += 1
    return starts


def run(*args, ok=True, stdin=None):
    r = subprocess.run([str(BIN), *map(str, args)], capture_output=True, text=True, input=stdin)
    answer = json.loads(r.stdout)
    assert answer["ok"] == ok, answer
    assert (r.returncode == 0) == ok
    return answer


def edit(project, *ops, ok=True):
    return run("apply", project, "-", ok=ok, stdin=json.dumps(ops))
