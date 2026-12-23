"""Builds index.html and deck.pdf from facts.json, model.csv and ../calls.csv."""
import base64, csv, html, json, statistics, subprocess
from pathlib import Path
from model import case

HERE = Path(__file__).parent
F = json.loads((HERE / "facts.json").read_text())
PENDING = '<span class="pend">Not available yet</span>'
LOGO = (HERE / "airtel.svg").read_text().replace("<svg ", '<svg class="logo" ', 1)
e = html.escape


def rows(p):
    with p.open() as f:
        return list(csv.DictReader(f))


def fact(k, empty=PENDING):
    return e(F[k]) if F[k] else empty


def link(k, label):
    return f'<a href="{e(F[k], quote=True)}">{label}<br><small>{e(F[k])}</small></a>' if F[k] else PENDING


def slide(n, title, body, src=""):
    return f'<section><header><h2>{title}</h2>{LOGO}</header><div class="body">{body}</div><footer><span>{src}</span><b>{n}</b></footer></section>'


def table(head, body, cls=""):
    h = "".join(f"<th>{x}</th>" for x in head)
    return f'<table class="{cls}"><tr>{h}</tr>' + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in body) + "</table>"


inr = lambda x: f"₹{x:,.0f}"
NAMES = ["Line fault to ticket", "Area outage", "Data used up", "Wrong last 4, twice", "Unknown number", "No to the summary",
         "Human, please", "Messy number", "Slow tool", "Tool fails", "Off-topic", "Repeat the ID"]

calls = [r for r in rows(HERE.parent / "calls.csv") if r["channel"] in ("web", "web-copy")]
latest, release = ({r["case"]: r[k] for r in calls} for k in ("result", "release"))
grid = "".join(f'<div class="case {F["tiles"][f"T{i:02}"][0]}"><b>T{i:02}</b> {n}<em>{e(F["tiles"][f"T{i:02}"][1])}</em></div>' for i, n in enumerate(NAMES, 1))
lat = [float(r["latency_ms"]) for r in calls if r["channel"] == "web" and r["latency_ms"] != "NA"]
count = lambda x: sum(r["result"] == x for r in calls)
score = (f"<b>{len(calls)}</b> voice calls: {count('PASS')} pass (audio check pending), {count('FAIL')} fail, {count('BLOCKED')} blocked before a full test" if calls else PENDING)
speed = fact("latency") if F.get("latency") else f"median <b>{statistics.median(lat) / 1000:.1f} s</b>, worst <b>{max(lat) / 1000:.1f} s</b> (n = {len(lat)})" if lat else PENDING

base, bad, even = case(.30), case(.60), case(.65)
pay = lambda c: f"{c['payback']:g} month{'s' if c['payback'] != 1 else ''}" if c["payback"] else "none"
step = lambda t, s="", c="": f'<div class="step {c}"><b>{t}</b><span>{s}</span></div>'

S = [
    f'''<section class="title"><div><h1>“My internet is not working.”</h1><p class="lead">One call. One clear next step.</p>
<p class="who"><b>Internet support voice agent for Airtel</b><br>Karan V Kulkarni · Section {fact("section")} · 23 December 2026</p></div><aside><img alt="Airtel logo" src="data:image/svg+xml;base64,{base64.b64encode((HERE / "airtel-full.svg").read_bytes()).decode()}"></aside>
<footer><span>Mesa School case study. Mock API and mock data. Not affiliated with or endorsed by Airtel.</span><b>1</b></footer></section>''',

    slide(2, "Every “no internet” call starts with the same manual checks",
          f'''<div class="cols"><div><p>Someone at home, working or studying, has lost their connection and wants it back now. Airtel’s home broadband alone serves about <b>15.4 million</b> customers.</p>
<p>Many causes are simple: an area outage, used-up data or a loose cable. A person still has to verify, check and log every call.</p></div>
<div class="stats"><div><b>{base["calls"]:,.0f}</b><span>eligible calls a month<br><small>estimate: 10,000 support calls × 20%</small></span></div>
<div><b>₹40</b><span>human cost per call<br><small>estimate</small></span></div>
<div><b>{inr(base["human_spend"])}</b><span>spent a month today<br><small>estimate: 2,000 × ₹40</small></span></div></div></div>''',
          'Customers: <a href="https://cxotoday.com/media-coverage/bharti-airtel-limited-q2-fy27-highlights/">Airtel Q2 FY27 highlights</a>, Sept 2026. Causes: Mesa case brief, p. 2. Call volumes and costs are estimates, not Airtel figures.'),

    slide(3, "When data is down, a phone call can still get through",
          '<div class="three">' + "".join(f'<div class="{c}"><h3>{h}</h3><p>{"</p><p>".join(x)}</p></div>' for c, h, x in [
              ("", "Today, a person", ["Asks for the number and account digits", "Looks up data, outages and the line", "Explains a fix and logs a ticket"]),
              ("hot", "The agent takes over", ["Verifies before sharing anything", "Runs only the checks that apply", "Waits, asks, then logs after a clear yes"]),
              ("", "A person still", ["Handles two failed checks", "Handles recharges and exceptions", "Repairs the line"])]) + '</div>'
          + '<p class="note">Callers can speak English, Hindi or a natural mix: <span lang="hi">“क्या अब इंटरनेट चल रहा है?”</span></p>',
          "Workflow: Mesa case brief, pp. 3–4. Our demo is a web call, so it does not prove reach during a real outage."),

    slide(4, "Call it yourself as Kiran, whose line is down",
          f'''<div class="cols demo"><div class="chat"><p class="me">My internet is not working.</p><p>Your fiber box is not getting a signal, and you already checked the green cable. Shall I raise a ticket for that?</p><p class="me">Yes, you can.</p><p>Ticket raised: A, T, four, five, five, six, three. Our team will act on it within twenty four hours.</p></div>
<div><div class="pair"><p><span class="label">Live agent</span>{link("call_link", "Start the web call") if F["call_link"] else "Open in Bolna with the agent ID<br><small>b7c1e2c1-46ef-404e-b5cf-24b1126d0817</small>"}</p><p><span class="label">Recording</span>{link("recording_link", "Play the recording") if F["recording_link"] else "Bolna Call History<br><small>23 Dec, 12:54, call 85d27 (full call, 2 min 21 s)</small>"}</p></div>
<p><span class="label">Test caller (mock)</span><b class="num">91000 00204</b>Last four 3388</p><p class="label">Listen for</p>
<ul><li>The number read back before any check</li><li>A pause while you check the green cable</li><li>No ticket until you say yes</li></ul></div></div>''',
          "Lines shown are excerpts from test call R09, 23 Dec 2026, earlier version v3. Mock account: Mesa test set, p. 21."),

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

    slide(7, "Proof: what passed, what failed and what is left",
          f'<div class="grid">{grid}</div><div class="cols proof"><p><span class="label">Calls</span>{score}</p><p><span class="label">Reply time</span>{speed}</p></div>'
          f'<div class="cols proof"><p><span class="label">12:43 call, failed</span>{fact("evidence_bad")}</p><p><span class="label">12:54 call, passed on its log</span>{fact("evidence_good")}</p></div>',
          "Test log: " + (f'<a href="{e(F["log_link"], quote=True)}">calls.csv on GitHub</a>' if F["log_link"] else "link added after live testing") + ". Chat = typed test on versions 7 and 8, 23 Dec (evidence/chat-tests.csv); no voice call on the current version yet. One later pass does not prove which change fixed it. Cases: Mesa test plan, pp. 23–24."),

    slide(8, f"Our estimate: {inr(base['cost'])} a call instead of ₹40, if 30% still need a person",
          '<div class="bars">' + "".join(f'<div><span>{n}</span><i class="{c}" style="width:{v / 40 * 100:.0f}%">{inr(v)}</i><small>{t}</small></div>' for n, v, c, t in [
              ("A person today", 40, "", "cost per call"),
              ("30% still need a person", base["cost"], "hot", f"saves {inr(base['saving'])} a month, pays back in {pay(base)}"),
              ("60% (weak case)", bad["cost"], "", f"saves {inr(bad['saving'])} a month, pays back in {pay(bad)}"),
              ("65% (break-even)", even["cost"], "", "saves nothing")]) + '</div>'
          + '<p>Cost per call = AI call (3 min × ₹4) + share handed over × ₹40 + ₹4,000 upkeep ÷ 2,000 calls. Setup is ₹28,000.</p>'
          + '<p class="note">Real test calls cost more: about ₹5.3 a minute (R08) and ₹8.5 (R03), at ₹90 to the dollar. That puts a call at ₹30 to ₹39.5, so the real saving may be much smaller.</p>',
          "Except the R03 and R08 costs, which come from Bolna, every number here is an estimate. For comparison, Bolna’s docs list $0.04–0.06 a minute (read 22 Dec 2026)."),

    slide(9, "Three ways this could hurt a customer",
          table(["Risk", "Prevent", "Detect", "Recover"], [
              ["<b>Shares account details with the wrong person</b>", "Verify first; two tries only", "Check every failed-verification call", "Stop, tell the support lead, retest"],
              ["<b>Raises a ticket without a yes</b>", "Recap, then wait for a new yes", "Match each ticket to the recording", "Stop, cancel the ticket, fix, retest"],
              ["<b>A check fails or is slow</b>", "One filler line; never guess", "Track tool errors and the slowest call", "Say so and offer a person"]], "tight")
          + '<p class="note"><b>Found and fixed, voice retest pending:</b> two text chats gave a ticket without a recap and yes, and the 13:07 call promised an email. Both fixes are live and passed text chat on 23 Dec. A real launch also needs the server to refuse tickets without consent.</p>',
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
body{margin:0;background:#fff;color:#1f2023;font:28px/1.4 "Helvetica Neue",Arial,"Kohinoor Devanagari","Noto Sans Devanagari",sans-serif;font-variant-numeric:tabular-nums}
section{width:1600px;height:900px;padding:56px 80px 40px;display:flex;flex-direction:column;page-break-after:always;overflow:hidden;position:relative}section:last-child{page-break-after:auto}
header{display:flex;justify-content:space-between;align-items:flex-start;gap:80px}.logo{width:64px;height:64px;flex:none}
h1{font-size:112px;line-height:1.02;margin:0 0 40px;letter-spacing:-4px}h2{font-size:52px;line-height:1.12;margin:0;letter-spacing:-1.5px;max-width:1240px}h3{font-size:30px;margin:0 0 24px}
.body{flex:1;display:flex;flex-direction:column;justify-content:center;gap:32px;min-height:0;padding-top:24px}p{margin:0 0 16px}ul{margin:0;padding-left:28px}li{margin-bottom:8px}
footer{display:flex;justify-content:space-between;gap:40px;font-size:18px;color:#5b5f65;padding-top:16px}footer b{color:#1f2023}
.title{padding:0;display:grid;grid-template-columns:1fr 520px}.title>div{background:#e40000;color:#fff;padding:80px;display:flex;flex-direction:column;justify-content:center}.title aside{display:grid;place-items:center}.title img{height:320px}
.title .lead{font-size:44px;margin:0 0 120px}.title .who{margin:0}.title footer{position:absolute;left:1120px;right:40px;bottom:40px;padding:0}
.label{display:block;color:#5b5f65;font-weight:700;font-size:22px;margin-bottom:8px}.cols{display:grid;grid-template-columns:1fr 1fr;gap:80px}
.stats>div{display:grid;grid-template-columns:270px 1fr;align-items:center;gap:24px;padding:24px 0;border-bottom:1px solid #d5d7da}.stats b{font-size:68px;line-height:1;letter-spacing:-2px;color:#e40000}
small{font-size:20px;color:#5b5f65;font-weight:400;overflow-wrap:anywhere}table{border-collapse:collapse;width:100%}th{text-align:left;font-size:22px;color:#5b5f65;font-weight:600}
td,th{padding:20px 24px 20px 0;border-bottom:1px solid #d5d7da;vertical-align:top}.tight td,.tight th{padding:12px 24px 12px 0;font-size:25px}
.three{display:grid;grid-template-columns:1fr 1.15fr 1fr}.three>div{padding:40px;background:#f4f4f5}.three>.hot{background:#e40000;color:#fff}.three p{margin:0;padding:20px 0;border-top:1px solid #cfd1d5;min-height:120px}.three .hot p{border-color:#ff8f8f;font-weight:600}
.chat{background:#f4f4f5;padding:40px;border-radius:24px;display:flex;flex-direction:column;gap:20px}.chat p{margin:0;background:#fff;padding:20px 24px;border-radius:20px;max-width:88%;align-self:flex-start}.chat .me{background:#e40000;color:#fff;align-self:flex-end}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:24px;margin-bottom:24px}.num{display:block;font-size:56px;line-height:1.2;letter-spacing:-1px}
.note{margin:0}.pend{display:inline-block;font-size:22px;color:#5b5f65;border:2px dashed #8b8f95;border-radius:8px;padding:4px 12px;font-weight:400}a{color:#b80000}
.step{background:#f4f4f5;border-radius:12px;padding:20px 16px;display:flex;flex-direction:column;gap:6px;min-width:0}.step b{font-size:25px;line-height:1.15}.step span{font-size:21px;line-height:1.25}
.flow{display:grid;grid-template-columns:repeat(7,1fr);gap:72px 28px}.flow .step{position:relative;min-height:136px}.flow .step:nth-child(-n+6)::after{content:"→";position:absolute;right:-28px;top:44px;font-size:28px}
.flow .exit{background:#fff;box-shadow:inset 0 0 0 2px #e40000}.exit::before{content:"↓";position:absolute;top:-58px;left:44%;color:#e40000;font-size:34px}.flow .end{background:#e40000;color:#fff}
.human{background:#1f2023;color:#fff;border-radius:12px;padding:20px 24px;margin:0;font-weight:600}.pipe,.weeks{display:grid;grid-template-columns:repeat(3,1fr);gap:24px}.weeks{grid-template-columns:repeat(4,1fr)}.weeks span{font-size:24px}.weeks .step:last-child{background:#e40000;color:#fff}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}.case{background:#f4f4f5;border-radius:8px;padding:14px 16px;font-size:22px}.case em{display:block;font-style:normal;color:#5b5f65;font-size:20px}.pass{background:#1f2023;color:#fff}.pass em{color:#fff;font-weight:700}.fail{background:#e40000;color:#fff}.chat-ok,.case.chat{background:#fff;display:block;box-shadow:inset 0 0 0 2px #1f2023}.case.split{background:#fff;box-shadow:inset 0 0 0 2px #e40000}.case.chat em{color:#1f2023;font-weight:700}.case.split em{color:#b80000;font-weight:700}.fail em{color:#fff}.proof p{margin:0;font-size:25px}
.bars>div{display:grid;grid-template-columns:340px 640px 1fr;align-items:center;gap:24px;padding:10px 0}.bars i{font-style:normal;font-weight:700;font-size:34px;background:#d9dbde;border-radius:8px;padding:12px 20px}.bars .hot{background:#e40000;color:#fff}.bars small{font-size:24px}
'''
(HERE / "index.html").write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=1600"><title>Airtel internet support voice agent</title><style>{CSS}</style><body>{"".join(S)}</body></html>')
subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless", "--disable-gpu", "--no-pdf-header-footer",
                f"--print-to-pdf={HERE / 'deck.pdf'}", (HERE / "index.html").as_uri()], check=True, capture_output=True, timeout=60)
print("built", len(S), "slides")
