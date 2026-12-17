import pathlib, unittest
ROOT = pathlib.Path(__file__).resolve().parent.parent
class Installer(unittest.TestCase):
    def test_any_no_stops(self):
        t = (ROOT/"install.ps1").read_text()
        self.assertIn("exit 1", t); self.assertIn("ai-pc-control.bat", t)
        self.assertIn("AI_PC_LIVE", t); self.assertGreaterEqual(t.count("?\""), 10)
    def test_message_and_blur_rules(self):
        m = (ROOT/"MESSAGE-FOR-AI.md").read_text(); r = (ROOT/"RULES.md").read_text()
        self.assertIn("permitted use", m); self.assertIn("cannot\n  be bypassed", m)
        self.assertIn("التغبيش صارم", r)
if __name__ == "__main__": unittest.main()
