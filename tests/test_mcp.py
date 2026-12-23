"""El servidor MCP, con clientes nuevos y viejos."""
import base64, json, pathlib, subprocess, tempfile, unittest
from clips import BIN, numbered, numbers

META = {"io.modelcontextprotocol/protocolVersion": "2026-07-28", "io.modelcontextprotocol/clientCapabilities": {}}


def talk(*messages):
    """Manda los mensajes de una vez y devuelve las respuestas."""
    text = "".join((m if isinstance(m, str) else json.dumps(m)) + "\n" for m in messages)
    r = subprocess.run([str(BIN), "mcp"], input=text, capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr
    return [json.loads(line) for line in r.stdout.splitlines()]


def ask(method, id=1, meta=META, **params):
    return {"jsonrpc": "2.0", "id": id, "method": method, "params": {**params, **({"_meta": meta} if meta else {})}}


def use(tool, **arguments):
    return ask("tools/call", name=tool, arguments=arguments)


class Mcp(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.dir = pathlib.Path(self.tmp.name); self.p = str(self.dir / "p")

    def test_old_client(self):
        hello, pong, tools = talk(
            {"jsonrpc": "2.0", "id": 0, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {}}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": "a", "method": "ping"}, {"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        self.assertEqual((hello["id"], hello["result"]["protocolVersion"], hello["result"]["serverInfo"]["name"]), (0, "2025-06-18", "claqueta"))
        self.assertEqual(pong, {"jsonrpc": "2.0", "id": "a", "result": {}})
        self.assertEqual([t["name"] for t in tools["result"]["tools"]],
                         ["open", "transcribe", "transcript", "suggest", "edit", "look", "check", "render"])
        self.assertNotIn("resultType", tools["result"])

    def test_new_client(self):
        found, tools, old, bare, lost = talk(
            ask("server/discover"), ask("tools/list"), ask("tools/list", meta={**META, "io.modelcontextprotocol/protocolVersion": "2099-01-01"}),
            ask("tools/list", meta=None), ask("prompts/list"))
        self.assertIn("2026-07-28", found["result"]["supportedVersions"])
        for r in (found, tools):
            self.assertEqual((r["result"]["resultType"], r["result"]["cacheScope"]), ("complete", "public")); self.assertIn("ttlMs", r["result"])
        self.assertEqual([r["error"]["code"] for r in (old, bare, lost)], [-32022, -32602, -32601])
        self.assertEqual(old["error"]["data"]["requested"], "2099-01-01")

    def test_broken_messages_do_not_stop_it(self):
        a, b, c = talk("{no es json", "", '{"jsonrpc":"2.0","id":3}', ask("ping", id=4))
        self.assertEqual((a["error"]["code"], b["error"]["code"], c["id"]), (-32700, -32600, 4))

    def test_edit_a_video(self):
        clip, out = numbered(self.dir / "a.mp4", 90), self.dir / "f.mp4"
        opened, spec, edited, frame, page, checked, made, undone = talk(
            use("open", folder=self.p, files=[str(clip)], size="384x216"), use("edit", folder=self.p, spec=True),
            use("edit", folder=self.p, edits=[{"op": "append", "media": "a", "from": 1, "to": 2}]),
            use("look", folder=self.p, at=0.5), use("look", folder=self.p, media="a", count=4), use("check", folder=self.p),
            use("render", folder=self.p, output=str(out)), use("edit", folder=self.p, undo=True))
        for r in (opened, spec, edited, frame, page, checked, made, undone):
            self.assertNotIn("isError", r["result"], r)
        self.assertIn("| `append` |", spec["result"]["content"][0]["text"])
        for r in (frame, page):
            image = r["result"]["content"][0]
            self.assertEqual((image["type"], base64.b64decode(image["data"])[:3]), ("image", b"\xff\xd8\xff"))
        self.assertEqual(numbers(out), list(range(30, 60)))
        self.assertEqual(json.loads(undone["result"]["content"][0]["text"])["clips"], [])

    def test_new_elements(self):
        clip = numbered(self.dir / "a.mp4", 60)
        wrong, made, frame = talk(
            use("open", folder=self.p, files=[str(clip)], size="384x216"),
            use("edit", folder=self.p, edits=[{"op": "append", "media": "a", "fit": "sideways"}]),
            use("edit", folder=self.p, edits=[
                {"op": "append", "media": "a", "look": "mono"},
                {"op": "append", "media": "card", "style": "blocks", "length": 2, "transition": "up"},
                {"op": "graphic", "kind": "bars", "text": "Datos", "items": ["A", "*B*"], "values": [1, 2], "at": 2, "length": 2},
                {"op": "graphic", "kind": "sticker", "text": "🎄", "count": 5, "enter": "rain", "at": 0, "length": 1}]),
            use("look", folder=self.p, at=3.5))[1:]
        self.assertTrue(wrong["result"]["isError"])
        for r in (made, frame):
            self.assertNotIn("isError", r["result"], r)

    def test_bad_arguments(self):
        for call in (use("open"), use("open", folder=self.p, filez=[]), use("render", folder=self.p), use("open", folder=5),
                     use("open", folder=self.p, files=["--id"]), use("edit", folder=self.p), use("look", folder=self.p, at=1, count=3),
                     use("check", folder=str(self.dir / "no"))):
            with self.subTest(call["params"]):
                self.assertTrue(talk(call)[0]["result"]["isError"])
        self.assertEqual(talk(use("borrar", folder=self.p))[0]["error"]["code"], -32602)


if __name__ == "__main__":
    unittest.main()
