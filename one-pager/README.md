# Airtel internet support voice agent
Karan V Kulkarni · Mesa School case study · mock data, not affiliated with Airtel

**Outcome:** a caller with no internet leaves with one correct next step: a fix time, a data answer, a working connection, a ticket they agreed to, or a person.

| Open | Link |
|---|---|
| Live agent | No share link yet. Agent ID `b7c1e2c1-46ef-404e-b5cf-24b1126d0817` |
| Recording | Pending |
| Pitch deck | [deck.pdf](../pitch/deck.pdf) |
| Prompt | [Bolna.txt](../Bolna.txt) |
| Tool JSON | [tools/](../tools); live ticket tool, which also asks for the caller's yes: [raise_ticket-live.json](raise_ticket-live.json) |
| Eval set and test log | [eval.csv](../eval.csv), [calls.csv](../calls.csv), [text chat tests](../evidence/chat-tests.csv), [evidence](../evidence/index.md) |

**Latency:** median 1.3 s, worst 1.5 s on the mobile-number turn (2 calls, Bolna log). **Cost per call:** ₹26 against ₹40 for a person (both estimates; formula in [model.csv](../pitch/model.csv)). Real test calls cost about ₹5.3 (R08, charged) and ₹8.5 (R03, Bolna’s breakdown) a minute at ₹90 to the dollar, not the ₹4 assumed. That puts a call at about ₹30 to ₹39.5.

**Never does:** raise a ticket without verification and a fresh, clear yes.
**Known limit:** in this build that rule lives in the prompt and tool descriptions. The mock API cannot check consent. A real launch needs the server to refuse tickets without it.
**Fixed, voice retest pending:** two text chats on 23 Dec gave a ticket without a recap and a clear yes, and the 13:07 call promised an email. Both fixes are live and passed text chat. No voice call has been made on this version.
**Stop rule:** one account leak, one ticket without a yes, or one invented promise.
