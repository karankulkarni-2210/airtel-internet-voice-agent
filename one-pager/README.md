# Airtel internet support voice agent
Karan V Kulkarni · Mesa School case study · mock data, not affiliated with Airtel

**Outcome:** a caller with no internet leaves with one correct next step: a fix time, a data answer, a working connection, a ticket they agreed to, or a person.

| Open | Link |
|---|---|
| Live agent | Pending |
| Recording | Pending |
| Pitch deck | [deck.pdf](../pitch/deck.pdf) |
| Prompt | [Bolna.txt](../Bolna.txt) |
| Tool JSON | [tools/](../tools) |
| Eval set and test log | [eval.csv](../eval.csv), [calls.csv](../calls.csv), [evidence](../evidence/index.md) |

**Latency:** not measured yet. **Cost per call:** ₹26 against ₹40 for a person (both estimates; formula in [model.csv](../pitch/model.csv)). One real test call (R03) cost about ₹8.5 a minute at ₹90 to the dollar, not the ₹4 assumed. At that rate a call costs about ₹39.5, so the saving almost disappears.

**Never does:** raise a ticket without verification and a fresh, clear yes.
**Known limit:** in this build that rule lives in the prompt and tool descriptions. The mock API cannot check consent. A real launch needs the server to refuse tickets without it.
**Stop rule:** one account leak, one ticket without a yes, or one invented promise.
