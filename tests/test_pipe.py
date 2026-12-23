"""Rattle dibuja cuadros, FFmpeg los codifica, y el video tiene justo esos cuadros."""
import json, pathlib, subprocess, tempfile, unittest

BIN = pathlib.Path(__file__).parents[1] / "bazel-bin/spikes/pipe/pipe"


class Pipe(unittest.TestCase):
    def test_frames(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = f"{tmp}/a.mp4"
            job = pathlib.Path(tmp, "job.json")
            job.write_text(json.dumps(dict(width=320, height=180, fps=30, frames=45, output=out)))
            subprocess.run([BIN, job], check=True, capture_output=True)
            seen = subprocess.run(
                ["ffprobe", "-v", "error", "-count_frames", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", out],
                check=True, capture_output=True, text=True).stdout.strip()
            self.assertEqual(seen, "45")

    def test_reports_a_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            job = pathlib.Path(tmp, "job.json")
            job.write_text(json.dumps(dict(width=320, height=180, fps=30, frames=5, output=f"{tmp}/no/existe.mp4")))
            self.assertNotEqual(subprocess.run([BIN, job], capture_output=True).returncode, 0)


if __name__ == "__main__":
    unittest.main()
