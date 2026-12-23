# Release v3

| Gate | Status |
|---|---|
| Tool templates, eval set, local rules tests | Pass, offline |
| Bolna agent, voice, tools | Saved and checked after reload; all four tools answered on R09 |
| T01 full call | Pass on R09, after fails on R03 and R08 |
| T02-T12 on web calls | Not run as separate calls |
| Transfer to a person | Not set up |
| Signed-out link, recording | Not checked |

**HOLD** until `python3 check.py v3` exits 0 and a person has listened to the calls.
