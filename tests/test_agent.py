import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from agent import Session, classify, parse


class Parse(unittest.TestCase):
    def test_chain(self):
        self.assertEqual(
            parse("M 500 300;L;T hello;K enter"),
            [("move", 500, 300), ("click_left",),
             ("type", "hello"), ("key", "enter")])

    def test_combo_and_scroll(self):
        self.assertEqual(parse("K ctrl+c;W -5"),
                         [("key", "ctrl+c"), ("scroll", -5)])

    def test_unknown(self):
        with self.assertRaises(ValueError):
            parse("Z 1")


class Policy(unittest.TestCase):
    def test_normal(self):
        self.assertEqual(classify(parse("M 1 2;L")), "normal")

    def test_delete_asks(self):
        self.assertEqual(classify(parse("K delete")), "ask")

    def test_bank_refused(self):
        self.assertEqual(classify(parse("T my bank login")), "refuse")

    def test_government_window_refused(self):
        self.assertEqual(classify(parse("L"), "Absher - أبشر"), "refuse")


class DryRun(unittest.TestCase):
    def test_moves_nothing(self):
        status, payload = Session(live=False).run("M 5 5;L;T secret123")
        self.assertEqual(status, "dry-run")
        self.assertNotIn("secret123", payload)  # typed text never echoed raw

    def test_pause_and_resume(self):
        s = Session(live=False)
        self.assertEqual(s.run("P")[0], "paused")
        self.assertEqual(s.run("L")[0], "paused")
        self.assertEqual(s.run("G")[0], "ok")
        self.assertEqual(s.run("L")[0], "dry-run")

    def test_refused_in_session(self):
        status, _ = Session(live=False).run("T payment card number")
        self.assertEqual(status, "refused")


if __name__ == "__main__":
    unittest.main()


class V12(unittest.TestCase):
    def test_subscribe_asks_and_bank_still_refused(self):
        self.assertEqual(classify(parse("T subscribe now")), "ask")
        self.assertEqual(classify(parse("T اشتراك")), "ask")
        self.assertEqual(classify(parse("T bank subscribe")), "refuse")

    def test_scheduler_roundtrip(self):
        import tempfile
        from datetime import datetime, timedelta, timezone
        import scheduler
        with tempfile.TemporaryDirectory() as d:
            store = Path(d) / "schedules.json"
            now = datetime(2026, 12, 17, tzinfo=timezone.utc)
            item = scheduler.add_schedule("check site", "1h",
                                          "max ~5000 tokens/run",
                                          now=now, store=store)
            self.assertEqual(item["credit_budget"], "max ~5000 tokens/run")
            self.assertEqual(scheduler.due_schedules(now=now, store=store), [])
            later = now + timedelta(hours=2)
            self.assertEqual(len(scheduler.due_schedules(now=later, store=store)), 1)
            scheduler.mark_run(item["id"], now=later, store=store)
            self.assertEqual(scheduler.due_schedules(now=later, store=store), [])
            self.assertTrue(scheduler.remove_schedule(item["id"], store=store))

    def test_interval_aliases(self):
        import scheduler
        from datetime import timedelta
        self.assertEqual(scheduler.parse_interval("weekly"), timedelta(weeks=1))
        self.assertEqual(scheduler.parse_interval("كل ساعة"), timedelta(hours=1))
        with self.assertRaises(ValueError):
            scheduler.parse_interval("whenever")

    def test_skills_and_connectors(self):
        import skills
        from connectors import recommend
        self.assertIn("blender", skills.list_skills())
        self.assertIn("Blender", skills.load_skill("blender"))
        self.assertIsNone(skills.load_skill("../agent"))
        rec = recommend("obs")
        self.assertEqual(rec["order"][-1], "mouse_keyboard")
        self.assertIn("mouse last", rec["note"])
