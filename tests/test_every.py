"""Cada operacion, campo y opcion, medidos en el video que sale. `Coverage` exige que no falte ninguno."""
import ast, hashlib, json, pathlib, re, unittest
from clips import ROOT, edit, ff, run
from test_look import Look, near, pixels

W, H = 36, 64
GRAY = (64, 64, 64)


class Base(Look):
    """Las ayudas de test_look, sin repetir sus pruebas."""


for name in [n for n in dir(Look) if n.startswith("test_")]:
    setattr(Base, name, None)


class Every(Base):
    def film(self, *edits, seconds=4, size="360x640", files=()):
        """Un video gris con esas ediciones, ya producido."""
        self.start(self.flat("a.mp4", "0x404040", seconds), *files, size=size)
        (self.p / "brand.json").write_text('{"primary": "#0000ff", "accent": "#ff00ff", "text": "#ffffff", "ink": "#000000"}')
        edit(self.p, dict(op="append", media="a"), *edits)
        return self.render()

    def render(self):
        out = self.dir / "f.mp4"; run("render", self.p, out); return out

    def grid(self, out, second, size=(W, H)):
        return pixels(out, size, round(second * 30))

    def painted(self, grid, base=GRAY):
        """Los puntos (x, y) que no son del fondo."""
        return [(x, y) for y, row in enumerate(grid) for x, c in enumerate(row) if not near(c, base, 24)]

    def middle(self, spots):
        return tuple(sum(s[i] for s in spots) / len(spots) for i in (0, 1))

    def photo(self, name="foto.png", chain="color=c=0xC83232:s=400x400"):
        ff("-f", "lavfi", "-i", chain, "-frames:v", 1, self.dir / name); return self.dir / name

    # Textos

    def test_title_enters(self):
        kinds = ["none", "fade", "pop", "slide", "rise", "blur", "type", "wave", "echo"]
        out = self.film(*[dict(op="graphic", kind="title", text="Hola HM", at=i, length=1, enter=k, exit="none", y=0.5) for i, k in enumerate(kinds)],
                        seconds=len(kinds))
        rest = self.grid(out, 0.9)
        for i, kind in enumerate(kinds):
            here = self.grid(out, i + 0.9)
            self.assertTrue(all(near(a, b, 40) for r, s in zip(here, rest) for a, b in zip(r, s)), kind)
            first = self.grid(out, i + 0.034)
            moved = sum(not near(a, b, 40) for r, s in zip(first, rest) for a, b in zip(r, s))
            self.assertEqual(moved > 0, kind != "none", (kind, moved))
        # Al escribir, el texto avanza de izquierda a derecha.
        half = self.painted(self.grid(out, 6.034)); full = self.painted(rest)
        self.assertLess(max(x for x, _ in half), max(x for x, _ in full) - 3)
        # El eco se sale del texto, y lo que sube llega desde abajo.
        self.assertGreater(len(self.painted(self.grid(out, 8.1), GRAY)), 0)
        low, still = (self.middle(self.painted(self.grid(out, t, (180, 320))))[1] for t in (4.07, 4.9))
        self.assertGreater(low, still + 2)

    def test_title_exits(self):
        kinds = ["none", "fade", "drop", "slide"]
        out = self.film(*[dict(op="graphic", kind="title", text="HMH", at=i, length=1, enter="none", exit=k, y=0.5) for i, k in enumerate(kinds)])
        strong = [sum(max(c) > 130 for r in self.grid(out, i + 0.966) for c in r) for i in range(4)]
        self.assertGreater(strong[0], 8); self.assertEqual(strong[1:], [0, 0, 0])
        still, falling, sliding = (self.middle(self.painted(self.grid(out, i + 0.9))) for i in (0, 2, 3))
        self.assertGreater(falling[1], still[1] + 0.4); self.assertGreater(sliding[0], still[0] + 0.3)

    def test_styles_and_colors(self):
        out = self.film(*[dict(op="graphic", kind="title", text="MMM *MMM*", at=i, length=1, enter="none", exit="none", y=0.5, size=0.8, style=s,
                               color="#00ff00", text_color="#ffff00") for i, s in enumerate(["outline", "block", "flat"])],
                        dict(op="graphic", kind="number", end_value=8, start_value=8, at=3, length=1, enter="none", style="flat", color="accent"))
        for i in range(3):
            colors = [c for r in self.grid(out, i + 0.5, (180, 320)) for c in r]
            self.assertTrue(any(near(c, (0, 255, 0), 40) for c in colors) and any(near(c, (255, 255, 0), 40) for c in colors), i)
        dark = [sum(max(c) < 24 for r in self.grid(out, i + 0.5, (180, 320)) for c in r) for i in range(3)]
        self.assertTrue(dark[0] > 5 and dark[1] > 50 and dark[2] < 3, dark)
        self.assertTrue(any(near(c, (255, 0, 255), 40) for r in self.grid(out, 3.5, (180, 320)) for c in r))

    def test_note_name_and_angle(self):
        out = self.film(dict(op="graphic", kind="note", text="MMMMMMMM", at=0, length=1, enter="none", y=0.5, color="primary", text_color="text"),
                        dict(op="graphic", kind="note", text="MMMMMMMM", at=1, length=1, enter="none", y=0.5, color="primary", angle=90),
                        dict(op="graphic", kind="note", text="MMMMMMMM", at=2, length=1, enter="type", y=0.5, color="primary"),
                        dict(op="graphic", kind="name", text="Ana", detail="Cargo", at=3, length=1, enter="none", color="#00ff00"))
        size = lambda spots: [max(s[i] for s in spots) - min(s[i] for s in spots) for i in (0, 1)]
        flat, tall = (size(self.painted(self.grid(out, t, (72, 128)))) for t in (0.5, 1.5))
        self.assertGreater(flat[0], flat[1] * 2)
        self.assertLess(abs(flat[0] - tall[1]) + abs(flat[1] - tall[0]), 5, (flat, tall))
        # La placa aparece entera desde el primer cuadro y las letras llegan despues.
        first, last = self.grid(out, 2.04, (72, 128)), self.grid(out, 2.8, (72, 128))
        self.assertEqual(size(self.painted(first)), size(self.painted(last)))
        self.assertTrue(any(near(c, (0, 255, 0), 40) for r in self.grid(out, 3.5) for c in r))

    def test_list_and_bars(self):
        out = self.film(dict(op="graphic", kind="bars", items=["*A*", "B", "C"], values=[10, 5, 2.5], decimals=1, prefix="$", suffix="M", at=0,
                             length=2, style="flat", color="#00ff00", text_color="#ffff00", y=0.5),
                        dict(op="graphic", kind="list", text="T", items=["uno", "dos"], at=2, length=1, style="panel", color="#0000ff"),
                        dict(op="graphic", kind="list", text="T", items=["uno", "dos"], at=3, length=1, style="flat"))
        grid = self.grid(out, 1.8, (180, 320))
        green = [x for y in range(320) for x in range(180) if near(grid[y][x], (0, 200, 0), 70)]
        high = lambda x: sum(not near(grid[y][x], GRAY, 24) for y in range(100, 250))
        a, b, c = (max(high(x) for x in part) for part in (range(20, 60), range(70, 110), range(120, 160)))
        self.assertTrue(green and max(green) < 65, "solo resalta la primera")
        self.assertTrue(a > b * 1.35 and b > c * 1.2, (a, b, c))
        self.assertGreater(len(self.painted(self.grid(out, 2.8))), 200); self.assertLess(len(self.painted(self.grid(out, 3.8))), 160)
        # A la mitad de la entrada las barras aun son bajas.
        self.assertLess(len(self.painted(self.grid(out, 0.3))), len(self.painted(self.grid(out, 1.8))) * 0.7)

    def test_stickers(self):
        shapes = ["cross", "check", "arrow", "circle", "underline", "spark", "💰", "🇨🇴"]
        out = self.film(*[dict(op="graphic", kind="sticker", text=s, at=i * 0.5, length=0.5, x=0.5, y=0.5, size=2, enter=e, exit="none",
                               **({} if i > 5 else {"color": "#00ff00"}))
                          for i, (s, e) in enumerate(zip(shapes, ["pop", "none", "draw", "draw", "draw", "fade", "slide", "none"]))],
                        dict(op="graphic", kind="sticker", text="cross", at=4, length=1, count=30, color="#00ff00"),
                        dict(op="graphic", kind="sticker", text="cross", at=5, length=2, count=1, enter="rain", color="#00ff00"),
                        dict(op="graphic", kind="sticker", text="cross", at=7, length=1, count=40, enter="rain", color="#00ff00"), seconds=8)
        for i, s in enumerate(shapes):
            spots = self.painted(self.grid(out, i * 0.5 + 0.45)); x, y = self.middle(spots)
            self.assertTrue(len(spots) > 8 and abs(x - 17.5) < 3 and abs(y - 31.5) < 4, (s, len(spots), x, y))
        many = self.painted(self.grid(out, 4.8))
        self.assertTrue(max(x for x, _ in many) - min(x for x, _ in many) > 25 and max(y for _, y in many) - min(y for _, y in many) > 40)
        early, late = (self.middle(self.painted(self.grid(out, t)))[1] for t in (5.5, 6.5))
        self.assertGreater(late, early + 20)
        self.assertGreater(len(self.painted(self.grid(out, 7.5))), 20)

    def test_emoji_inside_a_text(self):
        out = self.film(dict(op="graphic", kind="title", text="🟥🟥🟥", at=0, length=1, y=0.5, enter="none"),
                        dict(op="graphic", kind="title", text="👍🏽 ❤️ 1️⃣ 👩‍💻", at=1, length=1, y=0.5, enter="none"))
        self.assertGreater(sum(near(c, (221, 46, 68), 40) for r in self.grid(out, 0.5, (180, 320)) for c in r), 200)
        edit(self.p, dict(op="graphic", kind="title", text="\ue123", at=2, length=1))
        self.assertIn("simbolos", run("frame", self.p, 2.5, self.dir / "x.png", ok=False)["error"])

    # Subtitulos

    def test_captions(self):
        self.start(self.flat("a.mp4", "0x404040", 6))
        self.words("a", ("Uno", 0.2, 0.5), ("dos,", 0.5, 0.9), ("tres", 0.9, 1.4), ("cuatro.", 1.4, 1.9), ("Cinco", 3, 3.4), ("seis", 3.4, 4))
        (self.p / "brand.json").write_text('{"accent": "#ff00ff", "ink": "#000000"}')
        edit(self.p, dict(op="append", media="a"))
        look = lambda t: pixels(self.shot(t), (90, 160))
        has = lambda grid, color: sum(near(c, color, 60) for r in grid for c in r)
        for style in ("word", "box", "plain", "label"):
            edit(self.p, dict(op="captions", style=style, y=0.5, size=1.5, upper=True, most_words=2, color="#00ff00", text_color="#ffff00"))
            grid = look(1.2)
            self.assertEqual(has(grid, (0, 255, 0)) > 3, style != "plain", style)
            self.assertGreater(len(self.painted(look(3.6))), 20)
        spots = self.painted(look(1.8)); self.assertLess(abs(self.middle(spots)[1] - 80), 4)
        # Un texto que los reemplaza los esconde solo mientras se ve.
        edit(self.p, dict(op="graphic", kind="note", text="M", at=2.8, length=1, y=0.1, quiet=True))
        self.assertEqual(sum(y > 60 for _, y in self.painted(look(3.2))), 0)
        self.assertGreater(sum(y > 60 for _, y in self.painted(look(1.2))), 0)
        edit(self.p, dict(op="captions", style="none")); self.assertEqual(self.painted(look(1.2)), [])

    # Imagenes

    def test_fit(self):
        self.photo("foto.png", "color=c=0xC83232:s=640x360,drawbox=x=0:y=0:w=20:h=360:c=0x32C832:t=fill")
        self.start(self.dir / "foto.png")
        edit(self.p, *[dict(op="append", media="foto", length=1, fit=f, focus_x=0.5, focus_y=0.5) for f in ("fill", "fit", "blur")])
        out = self.render()
        fill, fit, blur = (self.grid(out, i + 0.5) for i in range(3))
        self.assertTrue(near(fill[2][18], (200, 50, 50)) and near(fit[2][18], (0, 0, 0)))
        self.assertTrue(near(blur[2][18], (160, 40, 40), 24), blur[2][18])
        for g in (fit, blur): self.assertTrue(near(g[32][18], (200, 50, 50)) and near(g[32][0], (50, 200, 50), 40), g[32][0])

    def test_scroll_and_zoom(self):
        ff("-f", "lavfi", "-i", "gradients=s=360x2560:c0=black:c1=white:x0=0:y0=0:x1=0:y1=2560", "-frames:v", 1, self.dir / "larga.png")
        ff("-f", "lavfi", "-i", "gradients=s=256x64:c0=black:c1=white:x0=0:y0=0:x1=256:y1=0,scale=2560:640", "-frames:v", 1, self.dir / "ancha.png")
        self.start(self.dir / "larga.png", self.dir / "ancha.png")
        edit(self.p, dict(op="append", media="larga", length=2, focus_y=0, focus_y_to=1), dict(op="append", media="ancha", length=2, focus_x=1, focus_x_to=0),
             dict(op="append", media="larga", length=1, zoom=2, zoom_to=1))
        out = self.render(); light = lambda t: pixels(out, (1, 1), round(t * 30))[0][0][0]
        down, back = [light(t) for t in (0, 0.5, 1, 1.5, 1.96)], [light(t) for t in (2, 3, 3.96)]
        steps = [b - a for a, b in zip(down, down[1:])]
        self.assertTrue(down[0] < 45 and down[-1] > 210 and max(steps[:3]) - min(steps[:3]) < 8, down)
        self.assertTrue(back[0] > 210 and back[2] < 45, back)

    def test_blur_looks_and_speed(self):
        self.photo("foto.png", "color=c=0xC83232:s=360x640,drawbox=x=0:y=0:w=180:h=640:c=0x3232C8:t=fill")
        self.start(self.dir / "foto.png")
        edit(self.p, *[dict(op="append", media="foto", length=1, **more) for more in
                       (dict(look="none"), dict(blur=0.5), dict(look="mono"), dict(look="retro"))], dict(op="append", media="foto", length=2, speed=2))
        self.assertEqual(run("show", self.p)["seconds"], 5)
        out = self.render(); row = lambda t: pixels(out, (90, 160), round(t * 30))[80]
        edge = lambda r: sum(not near(c, (200, 50, 50)) and not near(c, (50, 50, 200)) for c in r)
        self.assertLess(edge(row(0.5)), 5); self.assertGreater(edge(row(1.5)), 10)
        self.assertTrue(all(max(c) - min(c) < 6 for c in row(2.5)))
        retro = row(3.5); self.assertTrue(any(max(c) - min(c) > 6 for c in retro) and near(retro[5], (retro[5][0],) * 3, 6))

    def test_boxes(self):
        self.photo(); self.start(self.flat("a.mp4", "0x404040", 5), self.dir / "foto.png")
        place = dict(op="overlay", media="foto", length=1, enter="none", exit="none", radius=0)
        edit(self.p, dict(op="append", media="a"), dict(place, at=0, width=0.5, x=0.5, y=0.25), dict(place, at=1, width=0.5, border="#00ff00"),
             dict(place, at=2, width=0.5, angle=45), dict(place, at=3, width=1, height=0.25, y=0.125), dict(place, at=4, width=0.5, radius=0.5))
        out = self.render(); g = [self.grid(out, i + 0.5, (72, 128)) for i in range(5)]
        red = lambda grid: [(x, y) for y, r in enumerate(grid) for x, c in enumerate(r) if near(c, (200, 50, 50), 30)]
        self.assertLess(abs(len(red(g[0])) - 36 * 36), 90); self.assertLess(abs(self.middle(red(g[0]))[1] - 31.5), 1.5)
        self.assertTrue(any(near(c, (0, 255, 0), 60) for r in g[1] for c in r))
        spots = red(g[2]); self.assertGreater(max(x for x, _ in spots) - min(x for x, _ in spots), 44)
        self.assertLess(abs(len(spots) - 36 * 36), 160)
        self.assertEqual({y for _, y in red(g[3])}, set(range(32)))
        self.assertLess(abs(len(red(g[4])) - 3.1416 * 18 * 18), 90)

    def test_overlay_enters_and_exits(self):
        self.photo(); enters, exits = ["none", "fade", "slide", "rise", "grow", "blur"], ["none", "fade", "drop", "slide"]
        self.start(self.flat("a.mp4", "0x404040", 10), self.dir / "foto.png")
        edit(self.p, dict(op="append", media="a"),
             *[dict(op="overlay", media="foto", at=i, length=1, width=0.5, enter=k, exit="none") for i, k in enumerate(enters)],
             *[dict(op="overlay", media="foto", at=6 + i, length=1, width=0.5, enter="none", exit=k) for i, k in enumerate(exits)])
        out = self.render(); base = self.painted(self.grid(out, 0.5)); center = self.middle(base)
        for i in range(10):
            self.assertEqual(self.painted(self.grid(out, i + 0.5)), base, i)
        self.assertEqual(self.painted(self.grid(out, 0)), base); self.assertEqual(self.painted(self.grid(out, 6.966)), base)
        size = (180, 320); base = self.painted(self.grid(out, 0.5, size)); center = self.middle(base)
        seen = {k: self.painted(self.grid(out, i + 0.07, size), GRAY) for i, k in enumerate(enters)}
        self.assertGreater(self.middle(seen["slide"])[0], center[0] + 0.4); self.assertGreater(self.middle(seen["rise"])[1], center[1] + 0.4)
        self.assertLess(len(seen["grow"]), len(base))
        # Borroso a los lados: el rojo va subiendo de a poco desde el borde.
        reds = lambda t: len({c[0] // 8 for c in self.grid(out, t, size)[160]})
        self.assertGreater(reds(5.1), reds(1.1) + 4)
        for i, axis in ((8, 1), (9, 0)):
            self.assertGreater(self.middle(self.painted(self.grid(out, i + 0.9, size)))[axis], center[axis] + 0.4, exits[i - 6])
        self.assertEqual(self.painted(self.grid(out, 7.966)), [])

    def test_transitions(self):
        kinds = ["cut", "fade", "slide", "up", "zoom", "flash", "whip"]
        self.start(self.flat("a.mp4", "0x141414"), self.flat("b.mp4", "0xDCDCDC"))
        edit(self.p, *[dict(op="append", media="ab"[i % 2], **{"from": 1, "to": 2}, transition=k, transition_seconds=0.4)
                       for i, k in enumerate(["cut"] + kinds)])
        out = self.render(); light = lambda f: pixels(out, (1, 1), f)[0][0][0]
        for i, kind in enumerate(kinds):
            a, m, b = (light(f) for f in ((i + 1) * 30 - 8, (i + 1) * 30, (i + 1) * 30 + 8))
            self.assertGreater(abs(a - b), 150, kind)
            if kind in ("fade", "slide", "up", "whip"): self.assertTrue(70 < m < 170, (kind, m))

    def test_cards_shade_and_set(self):
        out = self.film(*[dict(op="append", media="card", style=s, color="#336699", length=1) for s in ("plain", "gradient", "blocks")],
                        dict(op="overlay", media="shade", style="top", color="#ff0000", at=0, length=1, enter="none"),
                        dict(op="overlay", media="shade", style="bottom", color="#ff0000", at=1, length=1, enter="none"), seconds=2)
        flat, slope, blocks = (self.grid(out, 2.5 + i) for i in range(3))
        self.assertTrue(all(near(c, (51, 102, 153)) for r in flat for c in r))
        self.assertFalse(near(slope[0][5], slope[63][5], 20)); self.assertTrue(near(slope[30][2], slope[30][33], 3))
        self.assertGreater(len({c for r in blocks for c in r}), 4)
        top, bottom = self.grid(out, 0.5), self.grid(out, 1.5)
        self.assertTrue(top[0][9][0] > 200 and near(top[40][9], GRAY) and bottom[63][9][0] > 200 and near(bottom[20][9], GRAY))
        edit(self.p, dict(op="set", at=2.5, track="video0", color="accent"))
        self.assertTrue(near(pixels(self.shot(2.5), (1, 1))[0][0], (255, 0, 255), 20))
        self.assertTrue(near(pixels(self.shot(3.02), (36, 64))[0][5], (51, 102, 153), 20))

    def test_only_cards(self):
        run("new", self.p, "--size", "360x640")
        edit(self.p, dict(op="append", media="card", length=1), dict(op="graphic", kind="title", text="Hola", at=0, length=1))
        self.assertEqual(run("render", self.p, self.dir / "f.mp4")["result"]["seconds"], 1)

    def test_logo(self):
        (self.dir / "marca.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect width="100" height="100" fill="#00c800"/></svg>')
        self.start(self.flat("a.mp4", "0x404040", 4), self.dir / "marca.svg")
        cut = lambda i: {"from": i, "to": i + 1}
        edit(self.p, dict(op="append", media="a", **cut(0)), dict(op="append", media="a", **cut(1), logo="#0000ff"),
             dict(op="append", media="a", **cut(2), logo="none"), dict(op="append", media="a", **cut(3)),
             dict(op="logo", media="marca", x=0.5, y=0.25, width=0.5))
        out = self.render(); spot = lambda t: self.grid(out, t)[16][18]
        self.assertTrue(near(spot(0.5), (0, 200, 0)) and near(spot(1.5), (0, 0, 255), 30) and near(spot(2.5), GRAY) and near(spot(3.5), (0, 200, 0)))
        self.assertTrue(near(self.grid(out, 0.5)[40][18], GRAY))
        edit(self.p, dict(op="logo", color="#ff0000", y=0.75), dict(op="set", at=1.5, logo="auto"))
        self.assertTrue(near(pixels(self.shot(1.5), (W, H))[48][18], (255, 0, 0), 30))
        edit(self.p, dict(op="logo", show=False)); self.assertTrue(near(pixels(self.shot(0.5), (W, H))[48][18], GRAY))

    def test_person(self):
        """Un muneco sobre un fondo liso: la red lo separa y lo que queda detras no lo tapa."""
        (self.dir / "m.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 640"><rect width="360" height="640" fill="#b8c4c8"/>'
            '<path d="M40 640C40 470 110 430 180 430S320 470 320 640Z" fill="#23406b"/><rect x="152" y="350" width="56" height="100" fill="#c98f6b"/>'
            '<ellipse cx="180" cy="290" rx="72" ry="92" fill="#e0a583"/><path d="M104 280C96 170 264 170 256 280C244 226 116 226 104 280Z" fill="#2b1c14"/>'
            '<circle cx="154" cy="284" r="8" fill="#20130d"/><circle cx="206" cy="284" r="8" fill="#20130d"/>'
            '<path d="M154 332Q180 352 206 332" stroke="#93433a" stroke-width="7" fill="none"/></svg>')
        self.start(self.dir / "m.svg")
        ff("-loop", 1, "-i", self.shot_of("m"), "-t", 2, "-r", 30, "-pix_fmt", "yuv420p", self.dir / "v.mp4")
        run("import", self.p, self.dir / "v.mp4")
        edit(self.p, dict(op="append", media="v"), dict(op="overlay", media="card", color="#00ff00", at=0, length=1, behind=True),
             dict(op="overlay", media="card", color="#00ff00", at=1, length=1), dict(op="overlay", media="v", at=1, length=1, cutout=True))
        out = self.render()
        for t in (0.5, 1.5):
            g = self.grid(out, t)
            self.assertTrue(near(g[29][18], (224, 165, 131), 40), (t, g[29][18])); self.assertTrue(near(g[56][18], (35, 64, 107), 40), (t, g[56][18]))
            for x, y in ((3, 6), (33, 6), (4, 30), (32, 30)): self.assertTrue(near(g[y][x], (0, 255, 0), 40), (t, x, y, g[y][x]))

    def shot_of(self, media):
        edit(self.p, dict(op="append", media=media, length=1)); out = self.shot(0.5); run("undo", self.p); return out

    # Sonido

    def test_sound_fades(self):
        self.start(self.flat("a.mp4", "0x404040", 4))
        edit(self.p, dict(op="append", media="a", fade_in=1, fade_out=2, even=False), dict(op="split", at=1.5), dict(op="loudness", target=0))
        raw = ff("-i", self.render(), "-ac", 1, "-ar", 8000, "-f", "s16le", "-").stdout
        peak = lambda t: max(abs(int.from_bytes(raw[i:i + 2], "little", signed=True)) for i in range(int(t * 8000) * 2, int((t + 0.05) * 8000) * 2, 2))
        full = peak(1.4)
        for t, share in ((0.025, 0.05), (0.475, 0.5), (1.6, 1), (2.975, 0.5), (3.9, 0.05)):
            self.assertLess(abs(peak(t) / full - share), 0.06, (t, peak(t) / full))

    # Todo junto

    def everything(self):
        self.photo()
        (self.dir / "marca.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 100"><rect width="300" height="100" fill="#00c800"/></svg>')
        self.start(self.flat("a.mp4", "0x305070", 4), self.flat("b.mp4", "0x507030", 4), self.dir / "foto.png", self.dir / "marca.svg")
        self.words("a", ("Los", 0.2, 0.5), ("neobancos", 0.5, 1.2), ("crecen.", 1.2, 1.8))
        edit(self.p, dict(op="append", media="a", to=3), dict(op="append", media="b", to=3, transition="whip", look="retro"),
             dict(op="append", media="card", style="blocks", length=2, transition="fade"), dict(op="logo", media="marca"), dict(op="captions", style="label"),
             dict(op="overlay", media="shade", at=0, length=3), dict(op="overlay", media="foto", at=1, length=3, width=0.5, border="text", angle=5, enter="blur", exit="drop"),
             dict(op="sound", media="b", at=0, length=5, volume_db=-12, duck=True, fade_out=1),
             dict(op="graphic", kind="title", text="Crecen 🚀", style="block", enter="type", at=1.2, length=2.5, quiet=True, y=0.7),
             dict(op="graphic", kind="bars", items=["2025", "2026"], values=[14.1, 17.3], decimals=1, at=6, length=2),
             dict(op="graphic", kind="sticker", text="💸", count=12, enter="rain", at=6, length=2),
             dict(op="graphic", kind="number", end_value=41.8, decimals=1, suffix=" %", text="de cada cien", at=4, length=1.5, angle=-4),
             dict(op="remove", **{"from": 1.5, "to": 2}), dict(op="progress"))

    def test_together_in_every_format(self):
        self.everything()
        for size in ("360x640", "640x360", "480x480", "480x600"):
            got = run("check", self.p, "--size", size)["result"]
            self.assertFalse([i for i in got if i["level"] == "error"], (size, got))
            out = self.dir / f"{size}.mp4"; r = run("render", self.p, out, "--draft", "--size", size)["result"]
            self.assertEqual(r["seconds"], 7.5)
            self.assertFalse([i for i in run("check", self.p, out, "--size", size)["result"] if i["level"] == "error"])

    def test_same_edits_same_video(self):
        self.everything()
        frames = lambda out: hashlib.sha256(ff("-i", out, "-map", "0:v", "-f", "rawvideo", "-").stdout).hexdigest()
        first = frames(self.render())
        edit(self.p, dict(op="set", at=1.4, track="graphics0", text="Otro", size=0.5)); self.assertNotEqual(first, frames(self.render()))
        run("undo", self.p); self.assertEqual(first, frames(self.render()))
        for f in (self.p / ".claqueta/cache").glob("t-*"): f.unlink()
        self.assertEqual(first, frames(self.render()))

    def test_old_projects_open(self):
        """Un proyecto de 0.1.0 no trae los campos nuevos y debe dar el mismo video."""
        self.photo(); out = self.film(dict(op="overlay", media="foto", at=1, length=1, width=0.5, enter="slide"),
                                      dict(op="graphic", kind="title", text="Hola", at=2, length=1), files=[self.dir / "foto.png"])
        edit(self.p, dict(op="captions", style="word"))
        self.words("a", ("hola", 0.2, 0.8)); out = self.render()
        before = [self.grid(out, t) for t in (1.1, 1.5, 2.5)]
        path = self.p / "claqueta.json"; data = json.loads(path.read_text())
        old_item = {"media", "fit", "focus_x", "focus_y", "volume_db", "zoom", "zoom_to", "span", "place", "enter", "transition", "clean", "even", "duck", "color"}
        old_text = {"kind", "text", "detail", "items", "start_value", "end_value", "decimals", "prefix", "suffix", "y", "x", "size", "enter"}
        data["items"] = [{k: v for k, v in i.items() if k in old_item} for i in data["items"]]
        for i in data["items"]:
            if i.get("place"): i["place"].pop("height", None)
        data["texts"] = [{k: v for k, v in t.items() if k in old_text} for t in data["texts"]]
        data["captions"] = {k: v for k, v in data["captions"].items() if k in ("style", "y", "size", "upper", "most_words")}
        data.pop("logo", None); path.write_text(json.dumps(data))
        self.assertEqual(before, [self.grid(self.render(), t) for t in (1.1, 1.5, 2.5)])

    def test_wrong_requests(self):
        self.photo(); self.start(self.flat("a.mp4", "0x404040", 2), self.dir / "foto.png"); edit(self.p, dict(op="append", media="a"))
        text = dict(op="graphic", at=0, length=1)
        wrong = [dict(text, kind="title", text="x", enter="rain"), dict(text, kind="title", text="x", exit="pop"), dict(text, kind="title", text="x", color="rojo"),
                 dict(text, kind="title", text="x", style="panel"), dict(text, kind="title", text="x", angle=200), dict(text, kind="title", text="x", count=2),
                 dict(text, kind="bars", items=["a", "b"], values=[1]), dict(text, kind="bars", items=["a"], values=[-1]), dict(text, kind="bars", items=["a"], values=[0]),
                 dict(text, kind="sticker", text="cross", count=61), dict(text, kind="sticker", text="cross", count=0), dict(text, kind="nada", text="x"),
                 dict(op="overlay", media="foto", at=0, length=1, border="text"), dict(op="overlay", media="foto", at=0, length=1, angle=5),
                 dict(op="overlay", media="foto", at=0, length=1, height=0.5), dict(op="overlay", media="foto", at=0, length=1, color="#ffffff"),
                 dict(op="overlay", media="card", at=0, length=1, style="top"), dict(op="overlay", media="foto", at=0, length=1, enter="pop"),
                 dict(op="set", at=0, blur=2), dict(op="set", at=0, look="sepia"), dict(op="set", at=0, logo="grande"), dict(op="set", at=0, fade_in=31),
                 dict(op="set", at=0, like="card"), dict(op="set", at=0, transition="barrido"), dict(op="set", at=0, focus_x_to=2), dict(op="set", at=0, color="#ffffff"),
                 dict(op="logo"), dict(op="logo", media="nada"), dict(op="logo", media="card"), dict(op="captions", style="label", color="x")]
        for one in wrong:
            edit(self.p, one, ok=False)
        self.assertEqual(run("show", self.p)["seconds"], 2)
        self.photo("card.png"); run("import", self.p, self.dir / "card.png")
        self.assertEqual(run("show", self.p)["media"][-1]["id"], "card-0")


class Coverage(unittest.TestCase):
    def test_nothing_is_left_out(self):
        """Todo campo de una edicion y toda opcion permitida se usan en alguna prueba."""
        ops = (ROOT / "crates/store/src/ops.rt").read_text(); kinds = (ROOT / "crates/draw/src/kinds.rt").read_text()
        body = ops[ops.index("pub struct Edit {"):]; fields = set(re.findall(r"^    pub (\w+):", body[:body.index("\n}\n")], re.M))
        lists = re.findall(r'choice\("\w+", [^;\n]*?&\[([^\]]+)\]', ops) + re.findall(r'only\("\w+", [^;\n]*?&\[([^\]]+)\]', kinds)
        lists += re.findall(r"pub const [A-Z]+: \[&str; \d+\] = \[([^\]]+)\]", kinds) + re.findall(r'&\[("plain", "gradient"[^\]]*|"top"[^\]]*)\]', ops)
        allowed = {v for l in lists for v in re.findall(r'"([^"]+)"', l)} | set(re.findall(r'^        "(\w+)"(?: \| "(\w+)")? =>', ops, re.M)[0])
        allowed |= {n for n in re.findall(r'^        "(\w+)"(?: \| "\w+")? => \{', ops, re.M)}
        used, names = set(), set()
        for path in pathlib.Path(__file__).parent.glob("test_*.py"):
            for node in ast.walk(ast.parse(path.read_text())):
                if isinstance(node, ast.Constant) and isinstance(node.value, str): used.add(node.value)
                if isinstance(node, ast.keyword): names.add(node.arg)
        self.assertTrue(len(fields) > 60 and len(allowed) > 50, (len(fields), len(allowed)))
        self.assertEqual((fields - names - used, allowed - used), (set(), set()))


if __name__ == "__main__":
    unittest.main()
