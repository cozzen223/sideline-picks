"""Checks for the pin calendar and the Buffer hand-off. Standard library only."""
import datetime
import importlib
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


class PipelineTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mp = importlib.import_module("make_pins")
        cls.cfg = json.loads((ROOT / "config.json").read_text())
        cls.queue = json.loads((ROOT / "pins" / "queue.json").read_text())

    def test_every_queue_board_exists_on_pinterest(self):
        boards = set(self.cfg["buffer"]["boards"])
        self.assertEqual({q["board"] for q in self.queue} - boards, set())
        self.assertEqual({p["board"] for p in self.mp.data["products"]} - boards, set())

    def test_booked_pins_keep_their_slot_and_the_rest_come_after(self):
        booked = self.mp.booked()
        queue = self.mp.schedule([dict(q) for q in self.queue], today=datetime.date(2026, 11, 29))
        fixed = [q for q in queue if self.mp.pin_file(q) in booked]
        rest = [q for q in queue if self.mp.pin_file(q) not in booked]
        for q in fixed:
            self.assertEqual(q["scheduled_at"], self.mp.local_slot(booked[self.mp.pin_file(q)]["due_at"]))
        if fixed and rest:
            self.assertGreater(min(q["scheduled_at"] for q in rest), max(q["scheduled_at"] for q in fixed))
        slots = [q["scheduled_at"] for q in queue]
        self.assertEqual(len(slots), len(set(slots)), "two pins share a slot")

    def test_photo_design_leads_for_pages_not_yet_pinned(self):
        booked_slugs = {q["slug"] for q in self.queue if q.get("buffer_post_id")}
        first = {}
        for q in sorted(self.queue, key=lambda q: q["scheduled_at"]):
            first.setdefault(q["slug"], q["variant"])
        for p in self.mp.data["products"]:
            if p["slug"] not in booked_slugs and self.mp.scene_file(p):
                self.assertEqual(first.get(p["slug"]), "scene", p["slug"])

    def test_every_pin_carries_the_disclosure(self):
        for q in self.queue:
            self.assertIn("As an Amazon Associate I earn from qualifying purchases.", q["description"])


if __name__ == "__main__":
    unittest.main()
