# Evidence index
Every row comes from a real Bolna web call. Release v1 is the agent before the voice, noise and language-request fixes; calls after them are v2. v3 adds Hinglish, spoken digits and the recap fix.

| Run | Case | Execution ID | Said by caller | Expected | Observed | Tool calls (no keys) | Yes at | ID read at | Wait (s) | Verdict and why | Caller knew the next step? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R01 | T01 | 7bc67 | Nothing captured | Account check starts | Greeting, then silence | None | - | - | - | BLOCKED: microphone | No |
| R02 | T01 | 39361 | Captured only as fragments | Account check starts | Asked for the number repeatedly | None | - | - | - | BLOCKED: audio in Chrome | No |
| R03 | T01 | 22a40dc1-fcd0-43c5-aa5f-886004c9c46b | Internet down, cable checked, asked for Hindi, then yes | Ticket after a clear yes, no false handoff | Ticket raised and ID repeated, but said three times it would connect a person | verify_account, check_outage, run_line_test, raise_ticket (all 200) | 3:04.7 | 3:08.3 | Not measured by this definition | FAIL: false handoff on a language request | Yes: ticket ID and 24 hours |
| R04 | T01 | 8d77d757-19b4-4cec-acc0-0ff845b36be9 | See notes | Full flow | 26 s; older settings had overwritten the fixes so the male voice answered; transcript not reviewed | Not reviewed | - | - | - | BLOCKED | No |
| R05 | T01 | 4de02ea7-64de-4d4f-96a9-c48757aca238 | See notes | Full flow | 51 s; same overwritten settings; transcript not reviewed | Not reviewed | - | - | - | BLOCKED | No |
| R06 | T01 | 42b8918f-c894-4e63-83a3-bb2cf5f2791c | Nothing captured | Full flow | 11 s; ended by Bolna with Transcription error | None | - | - | - | BLOCKED: speech service | No |
| R07 | T01 | bc4d74bc-1ad6-4c75-8e0e-0f042b497d2c | Nothing captured | Full flow | 11 s; Syl speech recognition connection error at 0.3 s | None | - | - | - | BLOCKED: speech service | No |
| R08 | T01 | 5e11dd01-339f-437c-bee5-fbb64829daf7 | Hindi greeting, asked for English, cable checked, yes to ticket, asked for the number again | Correct recap, ticket after yes, clear ticket number | Switched to English, ticket after a clear yes; recap wrongly said the line tested fine; digits spoken in another language | verify_account, check_outage, run_line_test, raise_ticket (all 200) | Before 1:30.8 | After 1:30.8 | Not measured by this definition | FAIL: wrong recap and unclear ticket digits | Yes: ticket ID and 24 hours |
| R09 | T01 | 85d27037-63dc-41f5-8be1-a9623707a101 | Asked for English, checked cable, still not working, yes to ticket, asked for the number slowly | Correct recap, ticket after yes, clear repeat | As expected; mid-call one misheard phrase made her briefly say the internet was working, corrected on the next turn | verify_account, check_outage, run_line_test, raise_ticket (all 200) | Before 1:49.0 | After 1:49.0 | Not measured by this definition | PASS, with D13 open | Yes: ticket number and 24 hours |

**Wait** = end of the caller's speech to the agent's first word, on the first verification turn. Use the same measure for every call.
