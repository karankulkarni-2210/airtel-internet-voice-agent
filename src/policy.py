"""Offline model of the call rules. It checks our logic; it does NOT control the live Bolna agent.

A call is an immutable state. step(state, event) returns the next state or raises Denied.
"""
import re
from dataclasses import dataclass, replace

ISSUES = {"no_internet", "slow_speed", "no_signal", "billing", "other"}
PRIORITIES = {"P1", "P2", "P3"}
SLA = {"P1": "within 4 hours", "P2": "within 24 hours", "P3": "within 48 hours"}


class Denied(Exception):
    pass


@dataclass(frozen=True)
class Proposal:
    mobile: str
    issue: str
    priority: str
    summary: str


@dataclass(frozen=True)
class Call:
    mobile: str = ""
    account: tuple = ()          # (pincode, data_left_gb) once verified
    failures: int = 0
    tool_failures: int = 0
    outage: object = None        # None = not checked
    line: str = ""               # "", "fault" or "ok"
    priority: str = "P3"
    still_down: bool = False
    asked_ticket: bool = False   # explicit request: technician, billing or outage ticket
    proposal: object = None
    approved: bool = False
    pending: str = ""            # tool in flight
    seq: int = 0                 # only the reply to the latest request counts
    receipt: tuple = ()          # (ticket_id, sla)
    end: str = ""                # human, closed or uncertain


def digits(text, n):
    if not isinstance(text, str) or not re.fullmatch(rf"[0-9]{{{n}}}", text):
        raise Denied(f"need exactly {n} digits")
    return text


def mobile(text):
    """Drop +91 only as a prefix that leaves ten digits. A ten-digit number may itself start with 91."""
    if not isinstance(text, str):
        raise Denied("mobile must be text")
    text = re.sub(r"^\s*plus\b", "+", text.lower())
    d = re.sub(r"[\s().-]", "", text)
    if re.fullmatch(r"\+?91[0-9]{10}", d):
        d = d[-10:]
    return digits(d, 10)


def allowed(s):
    """The only tools that may run now."""
    if s.end or s.pending or s.receipt:
        return set()
    if not s.account:
        return {"verify_account"} if s.failures < 2 and s.tool_failures < 2 else set()
    out = set()
    if s.approved and s.proposal:
        out.add("raise_ticket")
    if s.tool_failures < 2 and s.account[1] > 0:
        if s.outage is None:
            out.add("check_outage")
        elif s.outage is False and not s.line:
            out.add("run_line_test")
    return out


def may_offer_ticket(s):
    return bool(s.account) and not s.end and not s.receipt and (s.asked_ticket or (bool(s.line) and s.still_down))


def send(s, tool, args):
    """Check a request before it leaves. Approval is used up here, before any network call."""
    if tool not in allowed(s):
        raise Denied(f"{tool} not allowed now")
    if tool == "verify_account":
        s = replace(s, mobile=digits(args["mobile"], 10))
        digits(args["account_last4"], 4)
    elif tool == "check_outage":
        if args != {"pincode": s.account[0]}:
            raise Denied("pincode must come from the verified account")
    elif tool == "run_line_test":
        if args != {"mobile": s.mobile}:
            raise Denied("mobile must be the verified one")
    elif Proposal(**args) != s.proposal:
        raise Denied("ticket differs from what the caller approved")
    return replace(s, pending=tool, seq=s.seq + 1, approved=False)


def failed(r):
    status = r.get("status")
    return "error" in r or (isinstance(status, int) and status >= 400)


def receive(s, tool, seq, r):
    """Apply a reply. Late or duplicate replies are ignored; malformed ones fail closed."""
    if s.end == "human" or tool != s.pending or seq != s.seq:
        return s
    s = replace(s, pending="")
    if not isinstance(r, dict):
        r = {"error": "MALFORMED"}
    if tool == "raise_ticket":
        ok = (not failed(r) and r.get("created") is True
              and all(r.get(k) == getattr(s.proposal, k) for k in ("mobile", "issue", "priority"))
              and re.fullmatch(r"AT-[0-9]+", str(r.get("ticket_id", ""))) and r.get("sla") == SLA[s.proposal.priority])
        return replace(s, receipt=(r["ticket_id"], r["sla"])) if ok else replace(s, end="uncertain")
    if tool == "verify_account" and (r.get("error") == "ACCOUNT_NOT_FOUND" or (r.get("verified") is False and not failed(r))):
        return replace(s, failures=s.failures + 1, mobile="")
    broken = replace(s, tool_failures=s.tool_failures + 1)
    if failed(r):
        return broken
    if tool == "verify_account":
        data = r.get("data_left_gb")
        good = (r.get("verified") is True and r.get("mobile") == s.mobile and isinstance(data, (int, float))
                and not isinstance(data, bool) and data >= 0 and re.fullmatch(r"[0-9]{6}", str(r.get("pincode"))))
        return replace(s, account=(r["pincode"], data)) if good else broken
    if tool == "check_outage":
        good = r.get("pincode") == s.account[0] and isinstance(r.get("outage"), bool)
        return replace(s, outage=r["outage"]) if good else broken
    good = r.get("mobile") == s.mobile and (r.get("result") == "ok" or (
        r.get("result") == "fault" and r.get("self_fix") and r.get("recommended_priority") in PRIORITIES))
    return replace(s, line=r["result"], priority=r.get("recommended_priority", "P3")) if good else broken


def recap(s, issue, summary):
    """Freeze what will be sent. Any new recap cancels an earlier yes."""
    if not may_offer_ticket(s) or s.pending:
        raise Denied("no reason for a ticket yet")
    sentences = [x for x in re.split(r"[.!?]+(?:\s|$)", summary) if x.strip()]
    if issue not in ISSUES or not 1 <= len(sentences) <= 2:
        raise Denied("bad issue or summary")
    return replace(s, proposal=Proposal(s.mobile, issue, s.priority, summary), approved=False)


def answer(s, clear_yes):
    if clear_yes and not s.proposal:
        raise Denied("a yes before the recap is not consent")
    return replace(s, approved=True) if clear_yes else replace(s, proposal=None, approved=False)


def change_mobile(s):
    """New identity: forget everything except the failure counts and request number."""
    if s.receipt or s.pending == "raise_ticket":
        raise Denied("a ticket is already in progress")
    return Call(failures=s.failures, tool_failures=s.tool_failures, seq=s.seq)


def human(s):
    return replace(s, end="human", proposal=None, approved=False)


def speak_id(ticket_id):
    return " ".join(ticket_id.replace("-", ""))
