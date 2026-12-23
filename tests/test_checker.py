"""The checker must reject bad logs, and the business numbers must match the slides."""
import csv, sys, unittest
from pathlib import Path
ROOT = Path(__file__).parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "pitch")]
import check
from model import case, inputs


class Checker(unittest.TestCase):
    @unittest.skipUnless((ROOT / "START.md").exists(), "START.md is private")
    def test_required_orders_in_START_md_pass(self):
        lines = [x.strip("|\n").split("|") for x in (ROOT / "START.md").read_text().splitlines() if x[:3] in ("|T0", "|T1")]
        self.assertEqual(len(lines), 12)
        for c, events in lines:
            check.audit(events)
            check.scenario(c, events)

    def test_bad_traces_fail(self):
        for c, t in [("T01", "verified clear fault tried unresolved post created id sla"), ("T02", "verified outage line eta"),
                     ("T03", "verified exhausted area expiry offer"), ("T04", "failed disclosed failed offer"),
                     ("T06", "recap no post"), ("T07", "human transfer"), ("T09", "precall precall wait result")]:
            with self.assertRaises(ValueError, msg=c):
                check.audit(t)
                check.scenario(c, t)


class Money(unittest.TestCase):
    def test_slide_8(self):
        self.assertEqual([(case(e)["cost"], case(e)["saving"], case(e)["payback"]) for e in (.30, .60, .65, .80)],
                         [(26, 28000, 1), (38, 4000, 7), (40, 0, None), (46, -12000, None)])

    def test_no_calls_is_unavailable(self):
        self.assertIsNone(case(.3, {**inputs(), "monthly_calls": 0}))


if __name__ == "__main__":
    unittest.main()
