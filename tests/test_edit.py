"""De la orden al archivo: que cada cuadro y cada sonido queden donde deben."""
import hashlib, json, pathlib, random, subprocess, tempfile, unittest
from clips import beeps, edit, ff, numbered, numbers, run, RATE

W = ["--size", "384x216"]


class Edit(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.dir = pathlib.Path(self.tmp.name); self.p = self.dir / "proyecto"

    def start(self, *files, fps="30"):
        run("new", self.p, *W, "--fps", fps); run("import", self.p, *files)

    def render(self, name="fin.mp4", *more):
        out = self.dir / name
        return out, run("render", self.p, out, *more)["result"]

    def test_cut_and_join(self):
        a = numbered(self.dir / "a.mp4", 150)
        b = numbered(self.dir / "b.mp4", 90, first=1000)
        before = hashlib.sha256(a.read_bytes()).hexdigest()
        self.start(a, b)
        edit(self.p, dict(op="append", media="a", **{"from": 1, "to": 4}), dict(op="append", media="b", to=2),
             dict(op="remove", **{"from": 0.5, "to": 1.5}))
        out, r = self.render()
        self.assertEqual(numbers(out), [*range(30, 45), *range(75, 120), *range(1000, 1060)])
        self.assertEqual(r["frames"], 120)
        self.assertEqual(before, hashlib.sha256(a.read_bytes()).hexdigest(), "el original cambio")

    def test_hundreds_of_cuts_stay_in_sync(self):
        frames = 1800
        self.start(numbered(self.dir / "a.mp4", frames))
        edit(self.p, dict(op="append", media="a"))
        rng, left, ops = random.Random(7), list(range(frames)), []
        for _ in range(200):
            i = rng.randrange(0, len(left) - 10); n = rng.randrange(1, 6)
            # Conserva los cuadros con pitido, para poder medirlos.
            if any(f % 30 < 3 or f % 30 > 28 for f in left[i:i + n]): continue
            ops.append(dict(op="remove", **{"from": i / 30, "to": (i + n) / 30})); del left[i:i + n]
        self.assertGreater(len(ops), 100)
        edit(self.p, *ops)
        out, r = self.render("fin.mp4", "--draft")
        self.assertEqual(numbers(out), left)
        want = [left.index(s * 30) * RATE // 30 for s in range(frames // 30)]
        got = beeps(out)
        self.assertEqual(len(got), len(want))
        self.assertLess(max(abs(g - w) for g, w in zip(got, want)), RATE // 30, "mas de un cuadro de desfase")

    def test_insert_overlay_gap_and_undo(self):
        self.start(numbered(self.dir / "a.mp4", 90), numbered(self.dir / "b.mp4", 60, first=2000))
        edit(self.p, dict(op="append", media="a"))
        edit(self.p, dict(op="insert", media="b", at=1, to=0.5), dict(op="overlay", media="b", at=2, **{"from": 1, "to": 1.5}),
             dict(op="gap", at=3, length=0.2))
        out, _ = self.render()
        want = [*range(30), *range(2000, 2015), *range(30, 90)]
        want[60:75] = range(2030, 2045); want[90:90] = [0] * 6
        self.assertEqual(numbers(out), want)
        self.assertEqual(run("undo", self.p)["seconds"], 3)
        self.assertEqual(numbers(self.render("otra.mp4")[0]), list(range(90)))

    def test_speed(self):
        self.start(numbered(self.dir / "a.mp4", 120))
        for speed, num, den in [(2, 2, 1), (0.5, 1, 2), (1.5, 3, 2), (0.75, 3, 4)]:
            edit(self.p, dict(op="append", media="a", speed=speed, **{"from": 1, "to": 3}), dict(op="split", at=0.3))
            out, r = self.render(f"v{speed}.mp4")
            n = 60 * den // num
            self.assertEqual(numbers(out), [30 + i * num // den for i in range(n)], speed)
            run("undo", self.p)

    def test_ntsc(self):
        self.start(numbered(self.dir / "a.mp4", 300, fps="30000/1001"), fps="29.97")
        edit(self.p, dict(op="append", media="a"), dict(op="remove", **{"from": 2.002, "to": 4.004}))
        out, _ = self.render()
        self.assertEqual(numbers(out), [*range(60), *range(120, 300)])

    def test_phone_footage(self):
        """Cuadros variables y video girado."""
        a = numbered(self.dir / "a.mp4", 90)
        ff("-i", a, "-vf", "select='not(eq(mod(n,3),1))'", "-fps_mode", "vfr", "-c:v", "libx264", "-crf", "12", self.dir / "vfr.mp4")
        ff("-display_rotation", "90", "-i", a, "-c", "copy", self.dir / "girado.mp4")
        self.start(self.dir / "vfr.mp4", self.dir / "girado.mp4")
        media = {m["id"]: m for m in run("show", self.p)["media"]}
        self.assertEqual((media["girado"]["width"], media["girado"]["height"]), (216, 384))
        self.assertAlmostEqual(media["vfr"]["seconds"], 3, delta=0.05)
        edit(self.p, dict(op="append", media="vfr"))
        got = numbers(self.render()[0])
        self.assertLessEqual(max(abs(g - i) for i, g in enumerate(got)), 1)

    def test_hdr_footage(self):
        """Video de celular en HDR (HLG y PQ): debe salir en color estandar, legible y sin colores cambiados."""
        colors = [(180, 40, 40), (40, 150, 40), (40, 40, 180), (150, 150, 150)]
        src = ";".join(f"color=c=#{r:02x}{g:02x}{b:02x}:s=96x216:r=30:d=0.5[c{i}]" for i, (r, g, b) in enumerate(colors))
        src += ";[c0][c1][c2][c3]hstack=4,format=gbrp"
        for name, curve in [("hlg", "arib-std-b67"), ("pq", "smpte2084")]:
            clip = self.dir / f"{name}.mp4"
            ff("-filter_complex", f"{src},zscale=tin=bt709:pin=bt709:min=gbr:rin=pc:t={curve}:p=bt2020:m=bt2020nc:r=tv:npl=203,format=yuv420p10le",
               "-c:v", "libx265", "-x265-params", "log-level=none", "-color_primaries", "bt2020", "-color_trc", curve,
               "-colorspace", "bt2020nc", clip)
        self.start(self.dir / "hlg.mp4", self.dir / "pq.mp4")
        for name in ("hlg", "pq"):
            edit(self.p, dict(op="append", media=name))
            out, _ = self.render(f"salida-{name}.mp4")
            info = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
                                   "stream=color_transfer,color_primaries,pix_fmt", "-of", "json", out], capture_output=True, text=True, check=True)
            info = json.loads(info.stdout)["streams"][0]
            self.assertEqual(info["pix_fmt"], "yuv420p")
            self.assertEqual((info.get("color_transfer"), info.get("color_primaries")), ("bt709", "bt709"), name)
            raw = ff("-i", out, "-frames:v", 1, "-vf", "scale=in_color_matrix=bt709,format=gbrp,scale=4:1:flags=area,format=rgb24", "-f", "rawvideo", "-").stdout
            got = [tuple(raw[i * 3:i * 3 + 3]) for i in range(4)]
            for i in range(3):
                self.assertEqual(got[i].index(max(got[i])), i, (name, got))
                self.assertGreater(max(got[i]) - sorted(got[i])[1], 50, (name, got))
            self.assertLess(max(got[3]) - min(got[3]), 12, (name, got))
            self.assertTrue(90 < got[3][0] < 200, (name, got))
            run("undo", self.p)

    def test_cache_redoes_only_what_changed(self):
        self.start(numbered(self.dir / "a.mp4", 150))
        edit(self.p, dict(op="append", media="a"), *[dict(op="split", at=t) for t in (1, 2, 3, 4)])
        self.assertEqual(self.render()[1]["pieces_made"], 5)
        edit(self.p, dict(op="set", at=2.5, focus_x=0.1))
        self.assertEqual(self.render()[1]["pieces_made"], 1)

    def test_errors_change_nothing(self):
        a = numbered(self.dir / "a.mp4", 60)
        self.start(a); edit(self.p, dict(op="append", media="a"))
        saved = (self.p / "claqueta.json").read_text()
        r = edit(self.p, dict(op="split", at=1), dict(op="append", media="no-existe"), ok=False)
        self.assertIn("Operacion 2", r["error"]); self.assertIn("Hay: a", r["error"])
        for bad in [dict(op="volar"), dict(op="remove", **{"from": 2, "to": 1}), dict(op="split", at=-1), dict(op="split", att=1),
                    dict(op="append", media="a", speed=0)]:
            edit(self.p, bad, ok=False)
        run("render", self.p, a, ok=False)
        self.assertEqual(saved, (self.p / "claqueta.json").read_text())

    def test_strange_names(self):
        odd = self.dir / "Mi toma; rm -rf $HOME 'ñ' #1.mp4"
        numbered(self.dir / "a.mp4", 30).rename(odd)
        self.p = self.dir / "proyecto con 'comillas' y ñ"
        self.start(odd); m = run("show", self.p)["media"][0]["id"]
        edit(self.p, dict(op="append", media=m))
        self.assertEqual(numbers(self.render("salida ñ.mp4")[0]), list(range(30)))

    def test_frame(self):
        self.start(numbered(self.dir / "a.mp4", 90)); edit(self.p, dict(op="append", media="a"))
        run("frame", self.p, 1.5, self.dir / "x.png")
        self.assertEqual(numbers(self.dir / "x.png"), [45])


if __name__ == "__main__":
    unittest.main()
