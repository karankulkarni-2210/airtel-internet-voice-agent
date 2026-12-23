# Evidence index
Every row comes from a real Bolna web call. Release v1 is the agent before the voice, noise and language-request fixes; calls after them are v2.

| Run | Case | Execution ID | Said by caller | Expected | Observed | Tool calls (no keys) | Yes at | ID read at | Wait (s) | Verdict and why | Caller knew the next step? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R01 | T01 | 7bc67 | Nothing captured | Account check starts | Greeting, then silence | None | - | - | - | BLOCKED: microphone | No |
| R02 | T01 | 39361 | Captured only as fragments | Account check starts | Asked for the number repeatedly | None | - | - | - | BLOCKED: audio in Chrome | No |
| R03 | T01 | 22a40dc1-fcd0-43c5-aa5f-886004c9c46b | Internet down, cable checked, asked for Hindi, then yes | Ticket after a clear yes, no false handoff | Ticket raised and ID repeated, but said three times it would connect a person | verify_account, check_outage, run_line_test, raise_ticket (all 200) | 3:04.7 | 3:08.3 | Not measured by this definition | FAIL: false handoff on a language request | Yes: ticket ID and 24 hours |

**Wait** = end of the caller's speech to the agent's first word, on the first verification turn. Use the same measure for every call.
