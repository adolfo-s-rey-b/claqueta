"""Volumen, musica, ruido, color y las revisiones que hace el agente."""
import json, math, pathlib, re, struct, subprocess, unittest
from clips import RATE, beeps, edit, ff, numbered, numbers, run
import test_look
from test_look import near, pixels


def loudness(path):
    """Volumen percibido (LUFS) y pico real (dB)."""
    log = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(path), "-af", "ebur128=peak=true", "-vn", "-f", "null", "-"],
                         capture_output=True, text=True).stderr.split("Summary:")[1]
    return float(re.search(r"I:\s+(-?[\d.]+|-inf)", log)[1]), float(re.search(r"Peak:\s+(-?[\d.]+|-inf)", log)[1])


def level(path, tone, start, length=0.5):
    """Fuerza en dB de un tono dentro de un pedazo del sonido."""
    raw = ff("-ss", start, "-t", length, "-i", path, "-vn", "-ac", 1, "-ar", RATE, "-f", "s16le", "-").stdout
    data = struct.unpack(f"<{len(raw) // 2}h", raw)
    a = sum(x * math.cos(2 * math.pi * tone * i / RATE) for i, x in enumerate(data))
    b = sum(x * math.sin(2 * math.pi * tone * i / RATE) for i, x in enumerate(data))
    return 20 * math.log10(max(2 * math.hypot(a, b) / len(data) / 32768, 1e-6))


class Sound(unittest.TestCase):
    setUp, flat, start, shot, words = test_look.Look.setUp, test_look.Look.flat, test_look.Look.start, test_look.Look.shot, test_look.Look.words

    def tone(self, name, hz, seconds, volume, silent=None):
        """Un video gris con un tono; `silent` es un tramo mudo."""
        mute = f",volume=0:enable='between(t,{silent[0]},{silent[1]})'" if silent else ""
        out = self.dir / name
        picture = [] if out.suffix == ".wav" else ["-f", "lavfi", "-i", f"color=gray:s=320x180:r=30:d={seconds}"]
        ff(*picture, "-f", "lavfi", "-i", f"sine={hz}:r=48000:d={seconds},volume={volume}{mute}", "-shortest", out)
        return out

    def render(self, name="f.mp4"):
        out = self.dir / name; run("render", self.p, out); return out

    def test_final_volume(self):
        """Salga como salga la grabacion, el video queda a -14 LUFS y sin picos."""
        for name, volume in (("bajo", 0.05), ("alto", 7.5)):
            with self.subTest(name):
                self.p = self.dir / name
                self.start(self.tone(f"{name}.mp4", 440, 6, volume), size="320x180")
                edit(self.p, dict(op="append", media=name))
                got, peak = loudness(self.render(f"{name}-f.mp4"))
                self.assertAlmostEqual(got, -14, delta=0.7); self.assertLess(peak, -0.9)

    def test_target_can_change(self):
        self.start(self.tone("a.mp4", 440, 5, 1), size="320x180")
        edit(self.p, dict(op="append", media="a"), dict(op="loudness", target=-20))
        self.assertAlmostEqual(loudness(self.render())[0], -20, delta=0.7)
        edit(self.p, dict(op="loudness", target=5), ok=False)

    def test_clips_match(self):
        """Dos clips grabados con volumen distinto suenan parejo."""
        self.start(self.tone("a.mp4", 500, 4, 0.1), self.tone("b.mp4", 500, 4, 2), size="320x180")
        edit(self.p, dict(op="append", media="a"), dict(op="append", media="b"))
        out = self.render()
        self.assertAlmostEqual(level(out, 500, 1), level(out, 500, 6), delta=1)

    def test_music_steps_aside(self):
        """La musica baja cuando hay voz y vuelve cuando no la hay."""
        self.start(self.tone("voz.mp4", 300, 9, 1, silent=(3, 6)), self.tone("tema.wav", 2000, 20, 1), size="320x180")
        edit(self.p, dict(op="append", media="voz"), dict(op="sound", media="tema", at=0, length=9))
        out = self.render()
        talk, free, again = (level(out, 2000, t) for t in (1.5, 4.7, 7.5))
        self.assertGreater(free - talk, 6); self.assertGreater(free - again, 6)
        self.assertGreater(level(out, 300, 1.5) - talk, 10)

    def test_noise_goes_and_sync_stays(self):
        clip = numbered(self.dir / "a.mp4", 150)
        noisy = self.dir / "b.mp4"
        ff("-i", clip, "-f", "lavfi", "-i", "anoisesrc=a=0.02:c=white:r=48000:seed=7", "-filter_complex", "[0:a][1:a]amix=duration=first:normalize=0",
           "-c:v", "copy", noisy)
        self.start(noisy, size="384x216")
        edit(self.p, dict(op="append", media="b"))
        before = self.render("antes.mp4")
        edit(self.p, dict(op="set", at=1, clean=True))
        after = self.render("despues.mp4")
        # Ruido en una parte sin pitido, comparado con el pitido del mismo video.
        def floor(path):
            raw = ff("-ss", 2.5, "-t", 0.4, "-i", path, "-vn", "-ac", 1, "-f", "s16le", "-").stdout
            data = struct.unpack(f"<{len(raw) // 2}h", raw)
            return 20 * math.log10(max((sum(x * x for x in data) / len(data)) ** 0.5, 0.1)) - level(path, 1000, 2, 0.05)
        self.assertLess(floor(after), floor(before) - 4)
        for path in (before, after):
            self.assertEqual(numbers(path), list(range(150)))
            for i, at in enumerate(beeps(path)):
                self.assertLess(abs(at - i * RATE), RATE // 30, path)

    def test_roll_moves_only_the_picture(self):
        a, b = numbered(self.dir / "a.mp4", 90), numbered(self.dir / "b.mp4", 90, first=1000)
        self.start(a, b, size="384x216")
        edit(self.p, dict(op="append", media="a", to=2), dict(op="append", media="b", **{"from": 1}, to=3))
        before = self.render("antes.mp4")
        edit(self.p, dict(op="roll", at=2, seconds=0.5))
        after = self.render("despues.mp4")
        self.assertEqual(numbers(before), list(range(60)) + list(range(1030, 1090)))
        self.assertEqual(numbers(after), list(range(75)) + list(range(1045, 1090)))
        pcm = [ff("-i", p, "-vn", "-f", "s16le", "-").stdout for p in (before, after)]
        self.assertEqual(*pcm)
        edit(self.p, dict(op="roll", at=2.5, seconds=20), ok=False)


class Color(unittest.TestCase):
    setUp, flat, start, shot, words = test_look.Look.setUp, test_look.Look.flat, test_look.Look.start, test_look.Look.shot, test_look.Look.words

    def test_corrections(self):
        self.start(self.flat("gris.mp4", "0x808080", 1), self.flat("rojo.mp4", "0xA05050", 1))
        edit(self.p, dict(op="append", media="gris"), dict(op="append", media="rojo"))
        look = lambda at: pixels(self.shot(at), (1, 1))[0][0]
        gray, red = look(0.5), look(1.5)
        for change, test in (
            (dict(exposure=0.5), lambda g, r: g[0] > gray[0] + 15 and near(g, (g[0],) * 3, 3)),
            (dict(exposure=0, warmth=0.6), lambda g, r: g[0] > gray[0] + 4 and g[2] < gray[2] - 4),
            (dict(warmth=0, saturation=0.8), lambda g, r: near(g, gray, 3) and r[0] - r[1] > red[0] - red[1] + 20),
            (dict(saturation=-1), lambda g, r: near(g, gray, 3) and near(r, (r[0],) * 3, 4)),
            (dict(saturation=0, contrast=0), lambda g, r: near(g, gray, 3) and near(r, red, 3)),
        ):
            with self.subTest(change):
                edit(self.p, dict(op="set", at=0.5, **change), dict(op="set", at=1.5, **change))
                g, r = look(0.5), look(1.5)
                self.assertTrue(test(g, r), (gray, red, g, r))
        edit(self.p, dict(op="set", at=0.5, exposure=9), ok=False)

    def test_lut_with_a_strange_name(self):
        """Un .cube que cambia rojo por azul, en una carpeta con signos que FFmpeg interpreta."""
        cube = self.dir / "it's [un], look: raro;.cube"
        cube.write_text("LUT_3D_SIZE 2\n" + "".join(f"{b} {g} {r}\n" for b in (0, 1) for g in (0, 1) for r in (0, 1)))
        self.start(self.flat("a.mp4", "0xC83232", 1))
        edit(self.p, dict(op="append", media="a"), dict(op="set", at=0.5, lut=str(cube)))
        self.assertTrue(near(pixels(self.shot(0.5), (1, 1))[0][0], (50, 50, 200), 8))
        edit(self.p, dict(op="set", at=0.5, lut=str(self.dir / "no.cube")), ok=False)

    def test_like(self):
        for name, light in (("a", ""), ("b", ",lutrgb=r=val*0.6:g=val*0.7:b=val*0.9")):
            ff("-f", "lavfi", "-i", f"testsrc2=s=320x180:r=30:d=2,format=gbrp{light}", "-vf", "scale=out_color_matrix=bt709,format=yuv420p",
               "-colorspace", "bt709", "-crf", 8, self.dir / f"{name}.mp4")
        self.start(self.dir / "a.mp4", self.dir / "b.mp4", size="320x180")
        edit(self.p, dict(op="append", media="a"), dict(op="append", media="b"))
        look = lambda at: pixels(self.shot(at), (1, 1))[0][0]
        goal, raw = look(1), look(3)
        self.assertFalse(near(goal, raw, 20))
        edit(self.p, dict(op="set", at=3, like="a"))
        self.assertTrue(near(goal, look(3), 8), (goal, raw, look(3)))


class Review(unittest.TestCase):
    setUp, flat, start, shot, words = test_look.Look.setUp, test_look.Look.flat, test_look.Look.start, test_look.Look.shot, test_look.Look.words

    def said(self, *more):
        return [(i["level"], i["at"], i["what"]) for i in run("check", self.p, *more)["result"]]

    def test_clean_video_has_no_issues(self):
        clip = self.dir / "a.mp4"
        ff("-f", "lavfi", "-i", "testsrc2=s=640x360:r=30:d=4", "-f", "lavfi", "-i", "sine=300:d=4", clip)
        self.start(clip, size="640x360")
        edit(self.p, dict(op="append", media="a"), dict(op="graphic", kind="title", text="Hola", at=0.5, length=2))
        out = self.dir / "f.mp4"; run("render", self.p, out)
        self.assertEqual(self.said(out), [])

    def test_finds_problems(self):
        self.start(self.flat("a.mp4", "0x406080", 6), self.flat("mini.png", "red", size="64x64"))
        self.words("a", ("hola", 0.2, 0.8), ("cortada", 1.6, 2.4), ("fin", 4.0, 4.5))
        edit(self.p, dict(op="append", media="a", to=2), dict(op="append", media="a", **{"from": 3}), dict(op="gap", at=2, length=1),
             dict(op="overlay", media="mini", at=0, length=1),
             dict(op="graphic", kind="title", text="Un texto largo que nadie alcanza a leer en tan poco tiempo", at=5.2, length=0.6))
        out = self.dir / "f.mp4"; run("render", self.p, out)
        got = self.said(out)
        for level, at, text in (("error", 2, "Pantalla negra"), ("warning", 2, "cortada"), ("warning", 0, "borroso"),
                                ("warning", 5.2, "leerlo"), ("warning", 2, "negro"), ("warning", 3, "quieta")):
            self.assertTrue(any(l == level and abs(a - at) < 0.1 and text in w for l, a, w in got), (text, got))
        edit(self.p, dict(op="gap", at=99, length=1), ok=False)
        edit(self.p, dict(op="remove", **{"from": 0, "to": 1}))
        self.assertTrue(any("Vuelve a producirlo" in w for _, _, w in self.said(out)))

    def test_sheet(self):
        self.start(self.flat("a.mp4", "0xC83232", 2), self.flat("b.mp4", "0x3232C8", 2), size="640x360")
        edit(self.p, dict(op="append", media="a"), dict(op="append", media="b"))
        out = self.dir / "hoja.png"
        self.assertEqual(run("sheet", self.p, out, "--count", 4)["ok"], True)
        row = pixels(out, (4, 1))[0]
        self.assertTrue(row[0][0] > row[0][2] and row[1][0] > row[1][2] and row[2][2] > row[2][0] and row[3][2] > row[3][0], row)
        run("sheet", self.p, out, "--count", 2, "--media", "b")
        self.assertTrue(all(c[2] > c[0] for c in pixels(out, (2, 1))[0]))
        run("sheet", self.p, out, "--count", 0, ok=False)
        run("sheet", self.p, out, "--from", 3, "--to", 1, ok=False)
        self.assertEqual(len(list((self.p / ".claqueta/cache").glob("hoja-*"))), 0)


if __name__ == "__main__":
    unittest.main()
