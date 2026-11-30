import importlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


class SyncTest(unittest.TestCase):
    """pipeline.py sync keeps pins/buffer.json in line with edits made on the review page."""

    def test_sync_follows_a_design_swapped_in_buffer(self):
        pl = importlib.import_module("pipeline")
        with tempfile.TemporaryDirectory() as d:
            booked = Path(d) / "buffer.json"
            booked.write_text(json.dumps([
                {"file": "ski-mug.png", "post_id": "a" * 24, "due_at": "2026-12-05T12:30:00Z"},
                {"file": "heated-vest.png", "post_id": "b" * 24, "due_at": "2026-12-05T17:00:00Z"}]))
            posts = Path(d) / "posts.json"
            posts.write_text(json.dumps({"edges": [{"node": {
                "id": "a" * 24, "dueAt": "2026-12-06T01:30:00.000Z",
                "assets": [{"source": "https://raw.githubusercontent.com/x/y/main/pins/ski-mug--check.png?v=abc"}]}}]}))
            old, pl.BOOKED = pl.BOOKED, booked
            try:
                pl.sync([str(posts)])
            finally:
                pl.BOOKED = old
            got = {b["post_id"]: b for b in json.loads(booked.read_text())}
            self.assertEqual(got["a" * 24]["file"], "ski-mug--check.png")
            self.assertEqual(got["a" * 24]["due_at"], "2026-12-06T01:30:00Z")
            self.assertEqual(got["b" * 24]["file"], "heated-vest.png", "posts not listed stay booked as they were")


if __name__ == "__main__":
    unittest.main()
