"""Lo que se dice: pausas, tomas y transcripcion."""
import json, math, pathlib, random, struct, subprocess, tempfile, unittest
from clips import RATE, edit, ff, run


class Speech(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.dir = pathlib.Path(self.tmp.name); self.p = self.dir / "p"

    def talk(self, name, spans, seconds, noise=0):
        """Un video con tonos en `spans`, como si alguien hablara ahi, y ruido de fondo."""
        rng = random.Random(3); wav = self.dir / f"{name}.pcm"
        on = lambda t: any(a <= t < b for a, b in spans)
        wav.write_bytes(b"".join(struct.pack("<h", int(9000 * math.sin(i * 0.05) * on(i / RATE) + rng.uniform(-noise, noise)))
                                 for i in range(int(seconds * RATE))))
        out = self.dir / f"{name}.mp4"
        ff("-f", "lavfi", "-i", f"color=gray:s=64x64:r=30:d={seconds}", "-f", "s16le", "-ar", RATE, "-ac", 1, "-i", wav, out)
        return out

    def heard(self, media, text, start=0.0, each=0.3, gap=0.0):
        """Escribe una transcripcion: una palabra cada `each` segundos. La barra es una pausa de `gap`."""
        words, t = [], start
        for w in text.split():
            if w == "/": t += gap; continue
            words.append({"text": w, "from": round(t, 3), "to": round(t + each, 3)}); t += each
        folder = self.p / ".claqueta/voz"; folder.mkdir(exist_ok=True)
        (folder / f"{media}.json").write_text(json.dumps({"media": media, "key": "", "model": "", "language": "es", "words": words}))

    def script(self, text):
        path = self.dir / "guion.txt"; path.write_text(text)
        return run("script", self.p, path)["result"]

    def test_pauses_with_and_without_noise(self):
        spans = [(0.5, 2.0), (2.1, 3.0), (4.0, 5.0), (5.6, 7.0)]
        for noise in (0, 250):
            clip = self.talk(f"n{noise}", spans, 8, noise)
            p = self.dir / f"p{noise}"
            run("new", p, "--size", "64x64"); run("import", p, clip); edit(p, dict(op="append", media=f"n{noise}"))
            r = run("pauses", p, "--min", 0.5, "--keep", 0.2)["result"]
            got = [(e["from"], e["to"]) for e in reversed(r["edits"])]
            want = [(0.1, 0.4), (3.1, 3.9), (5.1, 5.5), (7.1, 7.9)]
            self.assertEqual(len(got), 4, got)
            self.assertLess(max(abs(x - y) for g, w in zip(got, want) for x, y in zip(g, w)), 0.04, (noise, got))
            edit(p, *r["edits"])
            self.assertAlmostEqual(run("show", p)["seconds"], 8 - 0.3 - 0.8 - 0.4 - 0.8, delta=0.15)
            self.assertEqual(run("pauses", p, "--min", 0.5)["result"]["silences"], 0)

    def test_steady_noise_has_no_pauses(self):
        clip = self.talk("a", [], 4, 3000)
        run("new", self.p, "--size", "64x64"); run("import", self.p, clip); edit(self.p, dict(op="append", media="a"))
        self.assertEqual(run("pauses", self.p)["result"]["silences"], 0)

    def test_script_picks_takes(self):
        run("new", self.p, "--size", "64x64")
        run("import", self.p, self.talk("a", [(0, 20)], 20), self.talk("b", [(0, 10)], 10))
        self.heard("a", "hoy vamos a hablar del dólar / hoy vamos a hablar del precio del dólar. / no sirve / Hoy vamos a hablar del precio del dólar.", gap=0.6)
        self.heard("b", "Primero mira la tasa de cambio. Luego compara tres bancos distintos.")
        r = self.script("# Título\n[a cámara] Hoy vamos a hablar del precio del dólar.\nPrimero, mira la tasa de cambio. Luego compara tres bancos distintos."
                        "\nHoy vamos a cerrar con una sorpresa enorme.")
        first = r["lines"][0]
        self.assertEqual((len(first["takes"]), first["chosen"]), (3, 2))
        self.assertEqual([t["changes"] for t in first["takes"]], [2, 0, 0])
        self.assertEqual(r["missing"], ["Hoy vamos a cerrar con una sorpresa enorme."])
        self.assertEqual([[s["text"] for s in e["said"]] for e in r["extra"]], [["no sirve"]])
        self.assertEqual([e["media"] for e in r["edits"]], ["a", "b"], "dos frases seguidas van en un solo corte")
        edit(self.p, *r["edits"])
        said = " ".join(p["text"] for p in run("transcript", self.p)["result"]["phrases"])
        self.assertEqual(said, "Hoy vamos a hablar del precio del dólar. Primero mira la tasa de cambio. Luego compara tres bancos distintos.")

    def test_transcript_follows_the_edit(self):
        run("new", self.p, "--size", "64x64"); run("import", self.p, self.talk("a", [(0, 6)], 6))
        self.heard("a", "uno dos tres cuatro cinco seis siete ocho", each=0.5)
        edit(self.p, dict(op="append", media="a", to=4, speed=2), dict(op="remove", **{"from": 0.5, "to": 1.0}))
        words = run("transcript", self.p, "--words")["result"]["words"]
        self.assertEqual([w["text"] for w in words], ["uno", "dos", "cinco", "seis", "siete", "ocho"])
        self.assertEqual([w["from"] for w in words], [0, 0.25, 0.5, 0.75, 1.0, 1.25])

    def test_skipped_words_are_heard_again(self):
        """Si whisper se salta una frase, se vuelve a escuchar ese pedazo."""
        wav = self.dir / "v.wav"
        subprocess.run(["espeak-ng", "-v", "es-419", "-s", "140", "-m", "-w", str(wav),
                        "Primero hablamos del ahorro. <break time='900ms'/> Despues viene la segunda idea. <break time='900ms'/> Y al final hay un resumen."],
                       check=True, capture_output=True)
        clip = self.dir / "toma.mp4"
        ff("-f", "lavfi", "-i", "color=gray:s=320x180:r=30", "-i", wav, "-shortest", clip)
        run("new", self.p, "--size", "320x180"); run("import", self.p, clip)
        run("transcribe", self.p, "--model", "small")
        whole = [w["text"] for w in run("transcript", self.p, "toma", "--words")["result"]["words"]]
        raw = max((self.p / ".claqueta/cache").glob("w-*.json"), key=lambda f: f.stat().st_size)
        data = json.loads(raw.read_text(errors="replace"))
        # Se borra de la primera lectura todo lo dicho en la segunda frase.
        start = next(w["from"] for w in run("transcript", self.p, "toma", "--words")["result"]["words"] if w["text"].lower().startswith("desp"))
        end = next(w["from"] for w in run("transcript", self.p, "toma", "--words")["result"]["words"] if w["text"].lower() == "y")
        for s in data["transcription"]:
            s["tokens"] = [t for t in s["tokens"] if not start - 0.2 <= t["t_dtw"] / 100 - 0.1 < end - 0.3]
        raw.write_text(json.dumps(data))
        run("transcribe", self.p, "--model", "small")
        again = [w["text"].lower() for w in run("transcript", self.p, "toma", "--words")["result"]["words"]]
        self.assertIn("segunda", " ".join(again)); self.assertGreaterEqual(len(again), len(whole) - 1)

    def test_real_transcription(self):
        """Voz sintetica en español por whisper.cpp, con el modelo pequeño."""
        pcm, truth = b"\0\0" * 16000, []
        for text, rest in [("La inflación bajó en Colombia este año.", 0.7), ("Mañana revisaremos los bancos.", 1.0)]:
            wav = subprocess.run(["espeak-ng", "-v", "es-419", "-s", "150", "--stdout", text], check=True, capture_output=True).stdout
            voice = subprocess.run(["ffmpeg", "-v", "error", "-i", "-", "-ar", "16000", "-ac", "1", "-f", "s16le", "-"], input=wav,
                                   check=True, capture_output=True).stdout
            data = struct.unpack(f"<{len(voice) // 2}h", voice)
            loud = [i for i, x in enumerate(data) if abs(x) > 300]
            truth.append(((len(pcm) // 2 + loud[0]) / 16000, (len(pcm) // 2 + loud[-1]) / 16000))
            pcm += voice[:loud[-1] * 2] + b"\0\0" * int(16000 * rest)
        (self.dir / "v.pcm").write_bytes(pcm)
        ff("-f", "s16le", "-ar", 16000, "-ac", 1, "-i", self.dir / "v.pcm", self.dir / "v.wav")
        run("new", self.p); run("import", self.p, self.dir / "v.wav")
        run("transcribe", self.p, "v", "--model", "small")
        got = run("transcript", self.p, "v")["result"]["phrases"]
        self.assertEqual(len(got), 2, got)
        self.assertIn("Colombia", got[0]["text"]); self.assertIn("bancos", got[1]["text"])
        for g, (a, b) in zip(got, truth):
            self.assertLess(max(abs(g["from"] - a), abs(g["to"] - b)), 0.08, (g, a, b))


if __name__ == "__main__":
    unittest.main()
