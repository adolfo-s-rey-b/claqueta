"""Lo que se ve encima: fotos, textos, subtitulos, transiciones, acercamientos y formatos."""
import json, pathlib, subprocess, tempfile, unittest
from clips import edit, ff, numbered, numbers, run

REFERENCES = pathlib.Path(__file__).parent / "referencias"


def pixels(path, size, at=None):
    """Los pixeles RGB de una imagen, o del cuadro `at` de un video, reducidos a `size`."""
    w, h = size
    pick = f"select=eq(n\\,{at})," if at is not None else ""
    raw = ff("-i", path, "-vf", f"{pick}scale=in_color_matrix=bt709,format=gbrp,scale={w}:{h}:flags=area,format=rgb24", "-frames:v", 1,
             "-f", "rawvideo", "-").stdout
    return [[tuple(raw[(y * w + x) * 3:(y * w + x) * 3 + 3]) for x in range(w)] for y in range(h)]


def near(a, b, slack=14):
    return all(abs(x - y) <= slack for x, y in zip(a, b))


class Look(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.dir = pathlib.Path(self.tmp.name); self.p = self.dir / "p"

    def flat(self, name, color, seconds=4, size="360x640"):
        out = self.dir / name
        still = out.suffix in (".png", ".jpg")
        voice = [] if still else ["-f", "lavfi", "-i", f"sine=300:d={seconds}"]
        ff("-f", "lavfi", "-i", f"color=c={color}:s={size}:r=30:d={seconds},format=gbrp", *voice, *(["-frames:v", 1] if still else
           ["-vf", "scale=out_color_matrix=bt709,format=yuv420p", "-colorspace", "bt709", "-crf", 8]), out)
        return out

    def start(self, *files, size="360x640"):
        run("new", self.p, "--size", size); run("import", self.p, *files)

    def shot(self, at, *more):
        out = self.dir / "cuadro.png"; run("frame", self.p, at, out, *more); return out

    def words(self, media, *words):
        folder = self.p / ".claqueta/voz"; folder.mkdir(exist_ok=True)
        (folder / f"{media}.json").write_text(json.dumps({"media": media, "key": "", "model": "", "language": "es",
            "words": [{"text": t, "from": a, "to": b} for t, a, b in words]}))

    def test_photo_covers_and_leaves(self):
        base = numbered(self.dir / "a.mp4", 90)
        self.start(base, self.flat("foto.png", "0xC83232"), size="384x216")
        edit(self.p, dict(op="append", media="a"), dict(op="overlay", media="foto", at=1, length=1))
        out = self.dir / "f.mp4"; run("render", self.p, out)
        got = numbers(out)
        self.assertEqual((got[:30], got[60:]), (list(range(30)), list(range(60, 90))))
        for at in (30, 45, 59):
            self.assertTrue(near(pixels(out, (1, 1), at)[0][0], (200, 50, 50)), at)

    def test_phone_photo_is_turned(self):
        """Los celulares guardan la foto acostada y anotan el giro en EXIF."""
        ff("-f", "lavfi", "-i", "color=c=0x2828B4:s=640x360,drawbox=w=320:h=360:c=0xC83232:t=fill,format=gbrp", "-frames:v", 1, "-q:v", 2, self.dir / "x.jpg")
        exif = b"Exif\0\0MM\0*\0\0\0\x08\0\x01\x01\x12\0\x03\0\0\0\x01\0\x06\0\0\0\0\0\0"
        raw = (self.dir / "x.jpg").read_bytes()
        (self.dir / "foto.jpg").write_bytes(raw[:2] + b"\xff\xe1" + (len(exif) + 2).to_bytes(2, "big") + exif + raw[2:])
        self.start(self.dir / "foto.jpg"); m = run("show", self.p)["media"][0]
        self.assertEqual((m["width"], m["height"]), (360, 640))
        edit(self.p, dict(op="append", media="foto", length=1)); got = pixels(self.shot(0.5), (1, 4))
        self.assertTrue(near(got[0][0], (200, 50, 50)) and near(got[3][0], (40, 40, 180)), got)

    def test_picture_in_picture_with_transparency(self):
        (self.dir / "logo.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
                                           '<rect width="50" height="100" fill="#00c800"/></svg>')
        self.start(self.flat("a.mp4", "0x2828B4"), self.dir / "logo.svg")
        edit(self.p, dict(op="append", media="a"), dict(op="overlay", media="logo", at=0, length=4, width=0.5, y=0.5, radius=0, enter="none"))
        got = pixels(self.shot(1), (36, 64))
        self.assertTrue(near(got[32][13], (0, 200, 0)), got[32][13])
        for y, x in [(32, 22), (32, 4), (10, 13)]:
            self.assertTrue(near(got[y][x], (40, 40, 180)), (y, x, got[y][x]))

    def test_transparent_video(self):
        ff("-f", "lavfi", "-i", "color=c=0xC80000@1:s=64x64:r=30:d=1,format=rgba,pad=128:64:0:0:color=black@0", "-c:v", "qtrle", self.dir / "c.mov")
        self.start(self.flat("a.mp4", "0x2828B4"), self.dir / "c.mov")
        edit(self.p, dict(op="append", media="a"), dict(op="overlay", media="c", at=1, width=0.8, radius=0, enter="none"))
        got = pixels(self.shot(1.5), (36, 64))[32]
        self.assertTrue(near(got[10], (200, 0, 0)), got[10]); self.assertTrue(near(got[26], (40, 40, 180)), got[26])

    def test_color_of_every_kind_of_footage(self):
        """Pantallas en RGB, video viejo en BT.601, y HD con y sin etiqueta: todos salen del mismo color."""
        kinds = {"rgb.mkv": ("640x360", "format=bgr0", ["-c:v", "ffv1"]),
                 "viejo.mp4": ("640x480", "scale=out_color_matrix=smpte170m,format=yuv420p", ["-colorspace", "smpte170m"]),
                 "sd.mp4": ("640x360", "scale=out_color_matrix=smpte170m,format=yuv420p", []),
                 "hd.mp4": ("1280x720", "scale=out_color_matrix=bt709,format=yuv420p", []),
                 "completo.mp4": ("1280x720", "scale=out_color_matrix=bt709:out_range=pc,format=yuv420p", ["-color_range", "pc", "-colorspace", "bt709"])}
        for name, (size, chain, more) in kinds.items():
            ff("-f", "lavfi", "-i", f"color=c=0xC86432:s={size}:r=30:d=0.4,format=gbrp", "-vf", chain, *more, self.dir / name)
        self.start(*[self.dir / n for n in kinds])
        edit(self.p, *[dict(op="append", media=n.split(".")[0]) for n in kinds])
        out = self.dir / "f.mp4"; run("render", self.p, out)
        for i, name in enumerate(kinds):
            got = pixels(out, (1, 1), i * 12 + 6)[0][0]
            self.assertTrue(near(got, (200, 100, 50), 10), (name, got))

    def test_transitions_keep_the_length(self):
        self.start(self.flat("a.mp4", "0x141414"), self.flat("b.mp4", "0xDCDCDC"))
        for kind in ("fade", "slide", "zoom", "flash"):
            edit(self.p, dict(op="append", media="a", to=2), dict(op="append", media="b", **{"from": 1, "to": 3}, transition=kind),
                 dict(op="overlay", media="b", at=2.1, length=0.5, width=0.1, radius=0))
            out = self.dir / f"{kind}.mp4"; r = run("render", self.p, out)["result"]
            self.assertEqual(r["frames"], 120)
            light = [pixels(out, (1, 1), t)[0][0][0] for t in (52, 60, 67)]
            self.assertLess(light[0], 40, kind); self.assertGreater(light[2], 170, kind)
            if kind == "fade": self.assertTrue(90 < light[1] < 160, light)
            run("undo", self.p)

    def test_zoom(self):
        ff("-f", "lavfi", "-i", "color=c=black:s=360x640:r=30:d=2,drawbox=x=120:y=260:w=120:h=120:c=white:t=fill", self.dir / "a.mp4")
        self.start(self.dir / "a.mp4")
        edit(self.p, dict(op="append", media="a", zoom=1, zoom_to=2), dict(op="split", at=1))
        out = self.dir / "z.mp4"; run("render", self.p, out)
        wide = [sum(px[0] > 128 for px in pixels(out, (360, 640), t)[320]) for t in (0, 29, 30, 59)]
        for got, want in zip(wide, (120, 180, 182, 240)):
            self.assertLess(abs(got - want), 6, wide)

    def test_captions_follow_the_voice(self):
        self.start(self.flat("a.mp4", "0x404040", 6))
        self.words("a", ("Ahorrar", 0.5, 1.0), ("sirve.", 1.0, 1.5), ("Siempre", 3.0, 3.5))
        (self.p / "brand.json").write_text('{"accent": "#ff00ff"}')
        edit(self.p, dict(op="append", media="a"), dict(op="captions", style="box"))
        def boxes(at):
            row = pixels(self.shot(at), (180, 320))
            hit = [x for line in row for x, c in enumerate(line) if near(c, (255, 0, 255), 40)]
            return (min(hit) + max(hit)) / 2 if hit else None
        first, second = boxes(0.7), boxes(1.2)
        self.assertLess(first, 90); self.assertGreater(second, 90)
        self.assertIsNone(boxes(0.2)); self.assertIsNone(boxes(2.5)); self.assertIsNotNone(boxes(3.2))
        # Al cortar el video, el subtitulo se corre con la voz.
        edit(self.p, dict(op="remove", **{"from": 1.6, "to": 2.6}))
        # El grupo anterior espera al siguiente si falta muy poco, para que no parpadee.
        self.assertGreater(boxes(1.95), 100); self.assertLess(abs(boxes(2.2) - 90), 3)

    def test_text_change_redoes_only_its_part(self):
        self.start(self.flat("a.mp4", "0x404040", 8)); out = self.dir / "f.mp4"
        edit(self.p, dict(op="append", media="a"), dict(op="graphic", kind="title", text="Uno", at=1, length=2),
             dict(op="graphic", kind="note", text="Dos", at=5, length=2))
        self.assertEqual(run("render", self.p, out)["result"]["pieces_made"], 5)
        edit(self.p, dict(op="set", track="graphics0", at=1.5, text="Otro"))
        self.assertEqual(run("render", self.p, out)["result"]["pieces_made"], 1)
        edit(self.p, dict(op="delete", track="graphics0", at=5.5))
        self.assertEqual([g["text"] for g in run("show", self.p)["graphics"]], ["Otro"])

    def test_graphics_survive_cuts(self):
        self.start(self.flat("a.mp4", "0x404040", 8))
        edit(self.p, dict(op="append", media="a"), dict(op="graphic", kind="number", end_value=-12.5, decimals=1, suffix="%", at=1, length=4),
             dict(op="graphic", kind="list", items=["Uno", "Dos"], at=2, length=4), dict(op="remove", **{"from": 2.5, "to": 3.5}),
             dict(op="gap", at=2, length=0.5), dict(op="progress"))
        r = run("render", self.p, self.dir / "f.mp4", "--draft")["result"]
        self.assertEqual(r["seconds"], 7.5)

    def test_text_stays_inside_in_other_formats(self):
        """Una altura elegida para vertical no saca el texto de la pantalla en horizontal."""
        self.start(self.flat("a.mp4", "0x305070", 3))
        edit(self.p, dict(op="append", media="a"), dict(op="graphic", kind="number", end_value=70, suffix=" %", text="de los colombianos no tiene", at=0, length=3, y=0.05),
             dict(op="graphic", kind="list", text="Tres", items=["Uno", "Dos", "Tres"], at=0, length=3, y=0.97))
        edit(self.p, dict(op="graphic", kind="note", text="Al lado", at=0, length=3, x=1))
        for size in ("640x360", "360x640", "360x360"):
            got = run("check", self.p, "--size", size)["result"]
            self.assertFalse([i for i in got if "se sale" in i["what"]], (size, got))

    def test_text_goes_to_one_side(self):
        self.start(self.flat("a.mp4", "0x000000", 2), size="640x360")
        edit(self.p, dict(op="append", media="a"), dict(op="graphic", kind="note", text="Uno", at=0, length=2, x=0.8))
        row = pixels(self.shot(1), (4, 1))[0]
        self.assertTrue(sum(row[3]) > 8 and row[:2] == [(0, 0, 0)] * 2, row)

    def test_captions_break_where_the_voice_does(self):
        """Las comas separan y ninguna frase deja su ultima palabra sola."""
        text = "Guárdalo en una cuenta aparte, que no uses. Después sube hasta llegar a meses."
        words = [(w, i * 0.3, i * 0.3 + 0.28) for i, w in enumerate(text.split())]
        self.start(self.flat("a.mp4", "0x000000", 6)); self.words("a", *words)
        edit(self.p, dict(op="append", media="a"), dict(op="captions", style="plain", y=2 / 3, size=0.6))
        # Con el texto centrado, el ancho de lo pintado dice cuantas palabras se ven juntas.
        wide = lambda i: sum(sum(c) > 12 for c in pixels(self.shot(i * 0.3 + 0.2), (60, 3))[1] + pixels(self.shot(i * 0.3 + 0.2), (60, 3))[2])
        lone = wide(len(words) - 1); two = wide(len(words) - 2)
        self.assertEqual(lone, two)

    def test_copy(self):
        self.start(self.flat("a.mp4", "0x305070", 2)); self.words("a", ("hola", 0.2, 0.8))
        edit(self.p, dict(op="append", media="a"), dict(op="captions", style="word"))
        other = self.dir / "otro"
        self.assertEqual(run("copy", self.p, other, "--size", "640x360")["width"], 640)
        edit(other, dict(op="remove", **{"from": 0, "to": 1}))
        (other / ".claqueta/voz/a.json").write_text("{}")
        self.assertEqual((run("show", self.p)["seconds"], run("show", self.p)["width"]), (2, 360))
        self.assertIn("hola", run("transcript", self.p)["result"]["phrases"][0]["text"])
        run("copy", self.p, other, ok=False)

    def number_needs_value(self):
        self.start(self.flat("b.mp4", "gray", 1)); edit(self.p, dict(op="append", media="b"))
        edit(self.p, dict(op="graphic", kind="number", text="47%", at=0, length=1), ok=False)
        edit(self.p, dict(op="graphic", kind="title", text="Hola", detail="nada", at=0, length=1), ok=False)
        self.p = self.dir / "q"

    def test_bad_requests(self):
        self.number_needs_value()
        self.start(self.flat("a.mp4", "gray")); edit(self.p, dict(op="append", media="a"))
        for bad in [dict(op="graphic", kind="title", at=0, length=1), dict(op="graphic", kind="nube", at=0, length=1),
                    dict(op="graphic", kind="title", text="x", at=9, length=1), dict(op="set", at=0, zoom=0.5),
                    dict(op="set", at=0, x=0.5), dict(op="set", at=0, transition="explota"), dict(op="delete", at=0),
                    dict(op="captions", style="arcoiris"), dict(op="graphic", kind="list", at=0, length=1)]:
            edit(self.p, bad, ok=False)
        edit(self.p, dict(op="captions"))
        self.words("a"); self.assertIn("transcri", run("render", self.p, self.dir / "x.mp4", ok=False)["error"])
        (self.p / ".claqueta/voz/a.json").unlink()
        self.assertIn("transcribe", run("render", self.p, self.dir / "x.mp4", ok=False)["error"])
        edit(self.p, dict(op="captions", style="none"), dict(op="graphic", kind="title", text="hola \ue123", at=0, length=1))
        self.assertIn("fuente", run("frame", self.p, 0.5, self.dir / "x.png", ok=False)["error"])

    def test_references(self):
        """Compara cada elemento con una imagen revisada a ojo. Para renovarlas: borrar la imagen y repetir."""
        self.start(self.flat("a.mp4", "0x5A7896", 6), size="1080x1920")
        self.words("a", ("¿Cuánto", 0.0, 0.6), ("ahorras", 0.6, 1.2), ("al", 1.2, 1.4), ("año?", 1.4, 2.0))
        each = {"titulo": dict(kind="title", text="Tres ideas para *ahorrar* más"),
                "nombre": dict(kind="name", text="Ana Gómez", detail="Economista"),
                "cifra": dict(kind="number", end_value=1250000, prefix="$", text="ahorro en un año"),
                "lista": dict(kind="list", text="Ideas", items=["Separa el 10%", "Revisa tus suscripciones", "Compara tasas"]),
                "nota": dict(kind="note", text="Dato de ejemplo"),
                "bloque": dict(kind="title", text="Más *crédito* 🚀", style="block", y=0.7),
                "barras": dict(kind="bars", text="Ahorro por año", items=["2024", "2025", "*2026*"], values=[4.2, 10, 17.3], decimals=1, prefix="$"),
                "dibujos": dict(kind="sticker", text="💰", count=9)}
        edit(self.p, dict(op="append", media="a"))
        for name, spec in each.items():
            edit(self.p, dict(op="graphic", at=0, length=5, **spec)); self.compare(name, 3.5); run("undo", self.p)
        for style in ("word", "label", "box"):
            edit(self.p, dict(op="captions", style=style)); self.compare(f"subtitulos-{style}", 0.9)
        self.compare("horizontal", 0.9, "--size", "1920x1080")

    def compare(self, name, at, *more):
        shot = self.shot(at, *more); path = REFERENCES / f"{name}.png"
        size = (320, 180) if more else (180, 320)
        if not path.exists():
            REFERENCES.mkdir(exist_ok=True)
            ff("-i", shot, "-vf", f"scale={size[0]}:{size[1]}:flags=area", "-frames:v", 1, path)
        a, b = pixels(shot, size), pixels(path, size)
        far = sum(not near(x, y, 24) for r, s in zip(a, b) for x, y in zip(r, s))
        self.assertLess(far, size[0] * size[1] * 0.002, name)


if __name__ == "__main__":
    unittest.main()
