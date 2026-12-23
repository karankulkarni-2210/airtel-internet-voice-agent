import sys, unittest
from dataclasses import replace
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
import policy as p

K = "9100000204"
SUM = "No internet since morning. Cable check did not help."


def run(s, tool, args, reply):
    s = p.send(s, tool, args)
    return p.receive(s, tool, s.seq, reply)


def verified(mobile=K, data=3100, pin="400076"):
    return run(p.Call(), "verify_account", {"mobile": mobile, "account_last4": "3388"},
               {"verified": True, "mobile": mobile, "pincode": pin, "data_left_gb": data})


def faulted():
    s = run(verified(), "check_outage", {"pincode": "400076"}, {"pincode": "400076", "outage": False})
    return run(s, "run_line_test", {"mobile": K}, {"mobile": K, "result": "fault", "self_fix": "x", "recommended_priority": "P2"})


def proposed():
    return p.recap(replace(faulted(), still_down=True), "no_internet", SUM)


ARGS = {"mobile": K, "issue": "no_internet", "priority": "P2", "summary": SUM}
OK = {"created": True, "ticket_id": "AT-42224", "mobile": K, "issue": "no_internet", "priority": "P2", "sla": "within 24 hours"}


class Policy(unittest.TestCase):
    def deny(self, f, *a):
        with self.assertRaises(p.Denied):
            f(*a)

    def test_T01_T12_ticket_once_then_repeat(self):
        s = run(p.answer(proposed(), True), "raise_ticket", ARGS, OK)
        self.assertEqual(p.speak_id(s.receipt[0]), "A T 4 2 2 2 4")
        self.assertEqual(s.receipt[1], "within 24 hours")
        self.deny(p.send, s, "raise_ticket", ARGS)

    def test_T02_T16_outage(self):
        s = run(verified(pin="560034"), "check_outage", {"pincode": "560034"}, {"pincode": "560034", "outage": True})
        self.assertEqual(p.allowed(s), set())
        self.deny(p.recap, s, "no_internet", SUM)
        self.assertEqual(p.recap(replace(s, asked_ticket=True), "no_internet", SUM).proposal.priority, "P3")

    def test_T03_no_data_stops_checks(self):
        self.assertEqual(p.allowed(verified(data=0)), set())

    def test_T04_T05_two_failures(self):
        for bad in ({"verified": False}, {"error": "ACCOUNT_NOT_FOUND", "status": 404}):
            s = p.Call()
            for _ in range(2):
                self.assertIn("verify_account", p.allowed(s))
                s = run(s, "verify_account", {"mobile": K, "account_last4": "0000"}, bad)
            self.assertEqual((p.allowed(s), s.account), (set(), ()))

    def test_T06_T14_no_and_early_yes(self):
        s = p.answer(proposed(), False)
        self.deny(p.send, s, "raise_ticket", ARGS)
        self.deny(p.answer, s, True)
        self.deny(p.answer, faulted(), True)

    def test_T07_T22_human_wins_and_late_reply_ignored(self):
        s = p.send(verified(), "check_outage", {"pincode": "400076"})
        h = p.human(s)
        self.assertEqual(p.receive(h, "check_outage", s.seq, {"pincode": "400076", "outage": False}), h)
        self.deny(p.send, p.human(p.answer(proposed(), True)), "raise_ticket", ARGS)

    def test_T08_numbers(self):
        for t in ("Plus 91 91000 00204", "+919100000204", "91000-00204", "919100000204"):
            self.assertEqual(p.mobile(t), K)
        for t in ("91000 0020", "९१००००0204", 9100000204, "0091 91000 00204"):
            self.deny(p.mobile, t)
        self.assertEqual(p.digits("0042", 4), "0042")

    def test_T09_no_parallel_or_duplicate(self):
        s = p.send(verified(), "check_outage", {"pincode": "400076"})
        self.assertEqual(p.allowed(s), set())
        done = p.receive(s, "check_outage", s.seq, {"pincode": "400076", "outage": False})
        self.assertEqual(p.receive(done, "check_outage", s.seq, {"pincode": "400076", "outage": True}), done)

    def test_T10_soft_401_is_an_error(self):
        bad = {"error": "UNAUTHORIZED", "status": 401, "verified": True}
        s = run(p.Call(), "verify_account", {"mobile": K, "account_last4": "3388"}, bad)
        self.assertEqual((s.account, s.tool_failures, s.failures), ((), 1, 0))

    def test_T11_plan_change_is_P3_billing(self):
        s = p.recap(replace(verified(), asked_ticket=True), "billing", "Caller wants a different plan.")
        self.assertEqual((s.proposal.issue, s.proposal.priority), ("billing", "P3"))

    def test_T15_new_summary_needs_new_yes(self):
        s = p.recap(p.answer(proposed(), True), "no_internet", "No internet since last night.")
        self.deny(p.send, s, "raise_ticket", ARGS)
        self.deny(p.send, p.answer(s, True), "raise_ticket", ARGS)

    def test_T18_new_mobile_clears_facts(self):
        s = p.change_mobile(replace(proposed(), failures=1))
        self.assertEqual((s.account, s.proposal, s.failures), ((), None, 1))

    def test_T20_T21_unclear_ticket_never_retried(self):
        for r in (None, {}, {**OK, "sla": "soon"}, {**OK, "mobile": "9100000201"}, {**OK, "status": 503}):
            s = run(p.answer(proposed(), True), "raise_ticket", ARGS, r)
            self.assertEqual((s.end, s.receipt), ("uncertain", ()))
            self.deny(p.send, s, "raise_ticket", ARGS)

    def test_T23_T24_bad_fields_never_leave(self):
        s = replace(faulted(), still_down=True)
        self.deny(p.recap, s, "wifi", SUM)
        self.deny(p.recap, s, "no_internet", "")
        self.deny(p.send, p.answer(proposed(), True), "raise_ticket", {**ARGS, "priority": "P9"})
        self.deny(p.send, verified(), "check_outage", {"pincode": "110017"})

    def test_healthy_line_still_down_can_get_P3(self):
        s = run(verified(), "check_outage", {"pincode": "400076"}, {"pincode": "400076", "outage": False})
        s = run(s, "run_line_test", {"mobile": K}, {"mobile": K, "result": "ok"})
        self.assertFalse(p.may_offer_ticket(s))
        self.assertEqual(p.recap(replace(s, still_down=True), "no_internet", SUM).proposal.priority, "P3")


if __name__ == "__main__":
    unittest.main()
