"""Builds index.html and deck.pdf from facts.json, model.csv and ../calls.csv."""
import csv, html, json, statistics, subprocess
from pathlib import Path
from model import case

HERE = Path(__file__).parent
F = json.loads((HERE / "facts.json").read_text())
PENDING = '<span class="pend">Pending live test</span>'
e = html.escape


def rows(p):
    with p.open() as f:
        return list(csv.DictReader(f))


def fact(k, empty=PENDING):
    return e(F[k]) if F[k] else empty


def link(k, label):
    return f'<a href="{e(F[k], quote=True)}">{label}<br><small>{e(F[k])}</small></a>' if F[k] else PENDING


def slide(n, title, body, src=""):
    return f'<section><h2>{title}</h2><div class="body">{body}</div><footer><span>{src}</span><b>{n}</b></footer></section>'


def table(head, body, cls=""):
    h = "".join(f"<th>{x}</th>" for x in head)
    return f'<table class="{cls}"><tr>{h}</tr>' + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in body) + "</table>"


inr = lambda x: f"₹{x:,.0f}"
NAMES = ["Line fault to ticket", "Area outage", "Data used up", "Wrong last 4, twice", "Unknown number", "No to the summary",
         "Human, please", "Messy number", "Slow tool", "Tool fails", "Off-topic", "Repeat the ID"]

calls = [r for r in rows(HERE.parent / "calls.csv") if r["channel"] in ("web", "web-copy")]
latest = {r["case"]: r["result"] for r in calls}
grid = "".join(f'<div class="case {latest.get(f"T{i:02}", "none").lower()}"><b>T{i:02}</b> {n}<em>{latest.get(f"T{i:02}", "Pending").title()}</em></div>'
               for i, n in enumerate(NAMES, 1))
lat = [float(r["latency_ms"]) for r in calls if r["channel"] == "web" and r["latency_ms"] != "NA"]
count = lambda x: sum(r["result"] == x for r in calls)
score = (f"<b>{len(calls)}</b> test calls: {count('PASS')} pass, {count('FAIL')} fail, {count('BLOCKED')} blocked" if calls else PENDING)
speed = f"median <b>{statistics.median(lat) / 1000:.1f} s</b>, worst <b>{max(lat) / 1000:.1f} s</b> (n = {len(lat)})" if lat else PENDING

base, bad, even = case(.30), case(.60), case(.65)
pay = lambda c: f"{c['payback']:g} month{'s' if c['payback'] != 1 else ''}" if c["payback"] else "none"
step = lambda t, s="", c="": f'<div class="step {c}"><b>{t}</b><span>{s}</span></div>'

S = [
    f'''<section class="title"><p class="kick">Voice AI for customer support</p><h1>“My internet is not working.”<br>One call. One clear next step.</h1>
<p class="lead">Airtel · inbound internet support voice agent</p><p>Karan V Kulkarni · Section {fact("section", '<span class="pend">to confirm</span>')} · 23 December 2026</p>
<footer><span>Mesa School case study. Mock API and mock data. Not affiliated with or endorsed by Airtel.</span><b>1</b></footer></section>''',

    slide(2, "Every “no internet” call starts with the same manual checks",
          f'''<div class="cols"><div><p>Someone at home, working or studying, has lost their connection and wants it back now. Airtel’s home broadband alone serves about <b>15.4 million</b> customers.</p>
<p>Many causes are simple: an area outage, used-up data or a loose cable. A person still has to verify, check and log every call.</p></div>
<div class="stats"><div><b>{base["calls"]:,.0f}</b><span>eligible calls a month<br><small>estimate: 10,000 support calls × 20%</small></span></div>
<div><b>₹40</b><span>human cost per call<br><small>estimate</small></span></div>
<div><b>{inr(base["human_spend"])}</b><span>spent a month today<br><small>estimate: 2,000 × ₹40</small></span></div></div></div>''',
          'Customers: <a href="https://cxotoday.com/media-coverage/bharti-airtel-limited-q2-fy27-highlights/">Airtel Q2 FY27 highlights</a>, Sept 2026. Causes: Mesa case brief, p. 2. Call volumes and costs are estimates, not Airtel figures.'),

    slide(3, "When data is down, a phone call can still get through",
          table(["Today a person does this", "The agent does this", "A person still does this"], [
              ["Asks for the number and account digits", "Verifies before sharing anything", "Handles two failed checks"],
              ["Looks up data, outages and the line", "Runs only the checks that apply", "Handles recharges and exceptions"],
              ["Explains a fix and logs a ticket", "Waits, asks, then logs after a clear yes", "Repairs the line"]])
          + '<p class="note">Callers can speak English, Hindi or a natural mix: <span lang="hi">“क्या अब इंटरनेट चल रहा है?”</span></p>',
          "Workflow: Mesa case brief, pp. 3–4. Our demo is a web call, so it does not prove reach during a real outage."),

    slide(4, "Call it yourself: Kiran’s internet has been down since morning",
          f'''<div class="cols"><div class="demo"><p class="label">Live agent</p><p class="big">{link("call_link", "Start the web call")}</p>
<p class="label">60-second recording</p><p class="big">{link("recording_link", "Play the recording")}</p></div>
<div><p class="label">Test details (mock)</p><p class="big mono">91000 00204<br>last four 3388</p><p class="label">Listen for</p>
<ul><li>The number read back before any check</li><li>A pause while you check the green cable</li><li>No ticket until you say yes</li><li>The ticket ID, one character at a time</li></ul></div></div>''',
          "Mock account from the Mesa test set, p. 21."),

    slide(5, "Seven steps to a ticket, with early exits",
          '<div class="flow">' + step("Verify", "mobile + last 4") + step("Data left?", "from the account") + step("Outage?", "by pincode") + step("Line test", "fault found")
          + step("Self-fix", "caller tries it") + step("Clear yes?", "after the recap") + step("Ticket", "ID read slowly", "end")
          + step("Fails twice", "offer a person", "exit") + step("Data used up", "say plan date, offer a person", "exit") + step("Outage", "say cause and fix time, stop", "exit")
          + '<div></div>' + step("It worked", "close the call", "exit") + step("No", "ask what to change, no ticket", "exit") + '<div></div></div>'
          + '<p class="human">At any point: “Let me talk to a person” → two-line summary → Transfer Call</p>',
          "Flow: Mesa case brief, pp. 4 and 23–24."),

    slide(6, "One agent, four tools, and one action that needs permission",
          f'''<div class="pipe">{step("Speech to text", fact("stt"))}{step("Language model", fact("llm"))}{step("Text to speech", fact("tts"))}</div>'''
          + table(["Tool", "What it does", "Allowed when"], [
              ["verify_account", "GET account, plan, data, pincode", "Mobile number read back"],
              ["check_outage", "GET outage by returned pincode", "Verified, data left"],
              ["run_line_test", "POST line test", "Verified, no outage, still down"],
              ["<b>raise_ticket</b>", "<b>POST ticket</b>", "<b>Verified, recap read, clear yes</b>"],
              ["Transfer Call", "Bolna built-in handoff", "Caller asks, or two failures: " + fact("transfer")]], "tight"),
          "Built on Bolna. API: Mesa sandbox, pp. 5–20. The rules live in the prompt and tool descriptions; see slide 9 for what that does not guarantee."),

    slide(7, "Proof: every test case, including the ones that failed" if count("FAIL") else "Proof: twelve test cases, scored from real calls" if calls else "Test plan: twelve cases, to be scored from real calls",
          f'<div class="grid">{grid}</div><div class="cols proof"><p><span class="label">Calls</span><br>{score}</p><p><span class="label">Wait after the caller stops</span><br>{speed}</p></div>'
          f'<div class="cols proof"><p><span class="label">Before</span><br>{fact("evidence_bad")}</p><p><span class="label">After</span><br>{fact("evidence_good")}</p></div>',
          "Test log: " + (link("log_link", "open") if F["log_link"] else "link added after live testing") + ". Tiles show the latest attempt. Cases: Mesa test plan, pp. 23–24."),

    slide(8, f"Our estimate: {inr(base['cost'])} a call instead of ₹40, if 30% still need a person",
          table(["Calls handed to a person", "Cost per call", "Saving a month", "Payback"], [
              ["30% (planning case)", f"<b>{inr(base['cost'])}</b>", f"<b>{inr(base['saving'])}</b>", f"<b>{pay(base)}</b>"],
              ["60% (weak case)", inr(bad["cost"]), inr(bad["saving"]), pay(bad)],
              ["65% (break-even)", inr(even["cost"]), inr(even["saving"]), pay(even)]], "money")
          + '<p>Cost per call = AI call (3 min × ₹4) + share handed over × ₹40 + ₹4,000 upkeep ÷ 2,000 calls. Setup is ₹28,000.</p>'
          + '<p class="note">If two in three calls still need a person, do not roll this out. One test call (R03) cost about ₹8.5 a minute at ₹90 to the dollar, not ₹4. At that rate a call costs about ₹39.5, so the saving almost disappears. Voice was 55% of it, so a cheaper voice comes first.</p>',
          "Except the R03 cost, which comes from Bolna’s call breakdown, every number here is an estimate. For comparison, Bolna’s docs list $0.04–0.06 a minute (read 22 Dec 2026)."),

    slide(9, "Three ways this could hurt a customer, and how we stop each one",
          table(["Risk", "Prevent", "Detect", "Recover"], [
              ["<b>Shares account details with the wrong person</b>", "Verify first; two tries only", "Check every failed-verification call", "Stop, tell the support lead, retest"],
              ["<b>Raises a ticket without a yes</b>", "Recap, then wait for a new yes", "Match each ticket to the recording", "Stop, cancel the ticket, fix, retest"],
              ["<b>A check fails or is slow</b>", "One filler line; never guess", "Track tool errors and the slowest call", "Say so and offer a person"]], "tight")
          + '<p class="note"><b>Known limit:</b> a prompt can be wrong. The mock API does not check consent, so a real launch needs the server to refuse any ticket without it.</p>',
          "Risks: Mesa grading criteria, p. 30, and our own review."),

    slide(10, "Give us four weeks and a small queue to prove it",
          '<div class="weeks">' + step("Week 1", "Measure today’s calls. Agent listens only.") + step("Week 2", "Takes a small share, with a supervisor.") + step("Week 3", "Fix the misses. Test again.")
          + step("Week 4", "Compare with matched human calls. Decide.") + '</div><div class="cols"><div><p class="label">Go only if (proposed)</p><ul><li>Cost per solved call is at least 10% lower</li><li>Repeat calls within 24 hours do not rise</li><li>Zero critical incidents</li></ul></div>'
          '<div><p class="label">We need from you</p><ul><li>A named support lead</li><li>A limited “no internet” queue</li><li>An approved handoff number</li><li>A budget cap</li></ul></div></div>'
          '<p class="human">One leaked account or one ticket without a yes stops the pilot that day.</p>',
          "Thresholds are proposals (estimate). Critical incident: disclosure, ticket without consent, or invented promise."),
]

CSS = '''
@page{size:1600px 900px;margin:0}*{box-sizing:border-box}html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{margin:0;background:#fff;color:#26282b;font:28px/1.4 "Helvetica Neue",Arial,"Kohinoor Devanagari","Noto Sans Devanagari",sans-serif;font-variant-numeric:tabular-nums}
section{width:1600px;height:900px;padding:56px 80px;display:flex;flex-direction:column;page-break-after:always;overflow:hidden;position:relative}
section:last-child{page-break-after:auto}
h1{font-size:76px;line-height:1.1;margin:0 0 40px;letter-spacing:-2px}h2{font-size:50px;line-height:1.14;margin:0 0 32px;letter-spacing:-1px;max-width:1400px}
.body{flex:1;display:flex;flex-direction:column;justify-content:center;gap:24px;min-height:0}p{margin:0 0 16px}ul{margin:0;padding-left:28px}li{margin-bottom:8px}
footer{display:flex;justify-content:space-between;gap:40px;font-size:18px;color:#5b5f65;border-top:1px solid #d5d7da;padding-top:16px;margin-top:24px}
.title{justify-content:center}.title footer{position:absolute;left:80px;right:80px;bottom:56px}.kick,.label{color:#a3161c;font-weight:700;font-size:22px;margin-bottom:8px}.lead{font-size:36px}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:64px}.stats>div{display:grid;grid-template-columns:250px 1fr;align-items:center;gap:24px;padding:20px 0;border-bottom:1px solid #d5d7da}.stats b{font-size:56px;color:#a3161c}
small{font-size:20px;color:#5b5f65;font-weight:400;overflow-wrap:anywhere}table{border-collapse:collapse;width:100%}th{text-align:left;font-size:22px;color:#5b5f65;font-weight:600}
td,th{padding:20px 24px 20px 0;border-bottom:1px solid #d5d7da;vertical-align:top}.tight td,.tight th{padding:12px 24px 12px 0;font-size:25px}.money td{font-size:36px}
.note{border-left:4px solid #a3161c;padding-left:20px;margin:0}.pend{display:inline-block;font-size:22px;color:#5b5f65;border:2px dashed #8b8f95;padding:2px 12px;font-weight:400}
.big{font-size:38px;margin-bottom:36px}a{color:#a3161c}.step{border:2px solid #26282b;padding:16px;display:flex;flex-direction:column;gap:6px;min-width:0}.step b{font-size:25px;line-height:1.15}.step span{font-size:21px;line-height:1.25}
.flow{display:grid;grid-template-columns:repeat(7,1fr);gap:72px 24px}.flow .step{position:relative;min-height:130px}.flow .step:nth-child(-n+6)::after{content:"→";position:absolute;right:-26px;top:40px;font-size:26px}
.exit{border-color:#a3161c}.exit::before{content:"↓";position:absolute;top:-58px;left:44%;color:#a3161c;font-size:34px}.end{background:#26282b;color:#fff}
.human{background:#f7ecec;padding:20px 24px;margin:16px 0 0;font-weight:600}.pipe,.weeks{display:grid;grid-template-columns:repeat(3,1fr);gap:24px}.weeks{grid-template-columns:repeat(4,1fr)}.weeks span{font-size:24px}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}.case{border:1px solid #d5d7da;border-left:6px solid #8b8f95;padding:12px 14px;font-size:22px}.case em{display:block;font-style:normal;color:#5b5f65;font-size:20px}
.pass{border-left-color:#1f7a44}.fail{border-left-color:#a3161c;background:#f7ecec}.blocked{border-left-style:dashed}.proof p{margin:0}
'''
(HERE / "index.html").write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=1600"><title>Airtel internet support voice agent</title><style>{CSS}</style><body>{"".join(S)}</body></html>')
subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless", "--disable-gpu", "--no-pdf-header-footer",
                f"--print-to-pdf={HERE / 'deck.pdf'}", (HERE / "index.html").as_uri()], check=True, capture_output=True, timeout=60)
print("built", len(S), "slides")
