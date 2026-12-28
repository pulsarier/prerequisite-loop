import json
import subprocess
import sys
import unittest
from pathlib import Path

from scripts.check import analyze

root = Path(__file__).resolve().parent


def sample(name):
    return json.loads((root / "examples" / (name + ".json")).read_text())


class FlowTests(unittest.TestCase):
    def test_examples(self):
        for name, expected in {"existing": 5, "valid": 12, "boundary": 12,
                               "expired": None, "too-short": None, "missing": None,
                               "circular": None}.items():
            with self.subTest(name=name):
                run = subprocess.run([sys.executable, root / "scripts/check.py",
                                      root / "examples" / (name + ".json")],
                                     capture_output=True, text=True)
                self.assertEqual(run.returncode, int(expected is None), run.stderr)
                self.assertEqual(json.loads(run.stdout)["minute"], expected)

    def test_cycle(self):
        self.assertEqual(analyze(sample("circular"))["blockers"][0]["path"],
                         ["email", "VPN", "certificate", "email"])

    def test_missing(self):
        self.assertEqual(analyze(sample("missing"))["blockers"][1]["path"][-1], "badge")

    def test_expiry(self):
        for name in ("expired", "too-short"):
            self.assertEqual(analyze(sample(name))["blockers"][1]["reason"], "window")

    def test_no_code(self):
        flow = sample("valid")
        flow["initial"] = []
        self.assertFalse(analyze(flow)["reachable"])

    def test_late_opening(self):
        flow = sample("valid")
        flow["steps"][-1]["opens"] = 9
        self.assertFalse(analyze(flow)["reachable"])

    def test_parallel(self):
        flow = sample("valid")
        flow["steps"].append(dict(id="orientation", needs=[], gives="trained", duration=6))
        flow["steps"][-2]["needs"].append("trained")
        self.assertEqual(analyze(flow)["minute"], 13)

    def test_faster_route(self):
        flow = sample("valid")
        flow["steps"].insert(0, dict(id="slow", needs=[], gives="certificate", duration=45))
        self.assertEqual(analyze(flow)["minute"], 12)

    def test_done(self):
        flow = sample("circular")
        flow["initial"] = ["email"]
        self.assertEqual(analyze(flow)["plan"], [])

    def test_invalid(self):
        for update in ({"duration": -1}, {"until": True}, {"expires": 1}, {"needs": "code"}):
            flow = sample("valid")
            flow["steps"][-1].update(update)
            with self.assertRaises(ValueError):
                analyze(flow)
