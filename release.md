# Release v3

| Gate | Status |
|---|---|
| Tool templates, eval set, local rules tests | Pass, offline |
| Bolna agent, voice, tools | Saved and checked after reload; all four tools answered on R09 |
| T01 full call | Failed on R03, R08 and the latest, R10 (v4). Passed on its log on R09 (v3); audio not confirmed. No voice call on the live version, v8 |
| Ticket only after a clear yes | Failed in two text chats; fix live in v7 and passed two text chats. Voice pending |
| T02-T06 | Passed text chat; T04 and T05 failed on v7 first, then passed on v8. Not run by voice |
| T07-T11 | T07 blocked, T08 and T11 partial, T09 and T10 not run |
| T12 | ID repeated correctly inside voice call R09 (v3) |
| Transfer to a person | Not set up |
| Signed-out link, recording | Not checked |

**HOLD** until `python3 check.py v3` exits 0 and a person has listened to the calls.
