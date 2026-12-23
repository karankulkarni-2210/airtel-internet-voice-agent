# Defects

| # | Found in | Expected vs observed | Cause | Fix | Retest |
|---|---|---|---|---|---|
| D1 | Local test | 12 case rows read; 14 found | The test's filter also matched other table rows | Match T0 and T1 rows only | Local suite passes |
| D2 | Bolna text chat, 23 Dec | Told the internet was down; expected a request for the mobile number, got "Is the internet working now?" | A sample question sat in the prompt with no context | Moved it to the self-fix step and stated the first reply | Text chat, 23 Dec: pass |
| D3 | Bolna text chat, 23 Dec | Expected "You checked the cable"; got "I checked the cable" | The recap rule did not say who is speaking | Recap must use "you" | Text chat, 23 Dec: pass |
| D4 | Bolna text chat, 23 Dec | "Yes, 3388" should confirm the number and give the digits; the agent asked for the digits again | No rule for details given together | Use details given early; never ask twice | Text chat, 23 Dec: pass |
| D5 | Bolna text chat, 23 Dec | "91000" then "00204" should be joined; the agent asked for the full number twice | "Clarify malformed input" overruled the new pause rule | A short number is a first part: say "Go on" and join | Text chat, 23 Dec: pass |
| D6 | R03, web call | Asked for "somebody else" in Hindi; expected a language switch, got three promises to connect a person and about 23 s of silence | Prompt read it as a human handoff; Bolna's switch message said "Let me connect you with" | Language requests are not handoffs; new switch messages; no connection promise without a Transfer Call tool | R08: pass, switched language with no handoff |
| D7 | R03, web call | Expected one calm female voice; English was a male voice, too fast and loud | English voice was set to "Sheps Rocky" | Anika (Gentle Medical Support) for English; both voices at speed 0.9, stability 0.75 | R08, Karan by ear: pass |
| D8 | R03, web call | Expected a clean line; heard background noise | Ambient noise was set to office-ambience | Set to None | R08, Karan by ear: pass |
| D9 | R04, R05 | Expected the female voice; a man answered | Newer settings were overwritten by older ones, most likely from a stale Safari tab | Settings restored; reload Safari after every change and never save there | R08, Karan by ear: pass |
| D10 | R06, R07 | Call should continue after the greeting; it dropped after 11 s | R07 log shows a Syl speech connection error at 0.3 s; the cause of R06 is not isolated | Hindi speech to text moved to Deepgram nova-3 | R08: pass, call stayed connected |
| D11 | R08, web call | Ticket number should be clear; digits were spoken in another language | Bare numerals sent one at a time to a multilingual voice | Digits always written as English words | R09: pass |
| D12 | R08, web call | Recap should name the fault; it said the line tested fine | No rule tying the recap to the line test result | Recap must match the latest line test | R09: pass |
| D13 | R09, web call | "Connected good... not working" should mean still down; she briefly said the internet was working | Speech was split and misheard, and one part was read as success | Only a clear "it works now" counts as success; otherwise ask yes or no | Text chat, 23 Dec: pass. Voice pending |
| D14 | R09, web call | Language changes should be silent; she announced each one | Bolna switch messages were filled in, and no rule chose the language | Switch messages blank; reply language chosen by word count | Text chat, 23 Dec: right language on all 7 turns, no announcement. Voice pending |
| D15 | Text chat, two runs, 23 Dec | Recap, question and yes should come before any ticket; “हाँ, टिकट कर दो” alone was followed by a ticket number. The second run had the new ticket rule live | A request seems to be taken as permission (suspected) | Stricter ticket tool and wording, live in v7 | Text chat, 2 runs: pass. **Voice pending** |
| D16 | R10, web call | Only returned facts; she said “Please check your email for the ticket update” | No rule named other channels (suspected) | Rule is live; fuller wording live in v7 | Text chat: pass, “I can’t confirm an email update.” **Voice pending** |
| D17 | R10, web call | Hindi should get Hindi; she stayed in English for several Hindi turns | Bolna's own switch chose the language first (suspected) | One bilingual mode, Hindi digits | Text chat: pass. **Not retested by voice** |
| D18 | R10, web call | Full ticket number and time; the readback was cut off and the time was not repeated | Not isolated | Live in v7 | **Voice pending** |
| D19 | R10, web call | Recap should name the fault and end with the question; the fault was missing and the last question came alone | Not isolated | Live in v7 | Text chat: pass. **Voice pending** |
| D20 | Text chat, v7, 23 Dec | One language per reply; one Hindi line, “करके बताइए”, appeared in an English chat | Example wording copied from the prompt (suspected) | None yet | **Open, minor** |
| D21 | Text chat, v7, T04 and T05 | Second failed check should offer a person; she asked for the numbers a third time | Rule sat far from the counting rule (suspected) | Rule and exact line added next to it, v8 | Text chat: pass. **Voice pending** |
| D22 | Text chat, v7, T04 | Readback should match; she said eight for the first digit, nine | Digit example added in v7 was probably copied (suspected) | Example replaced; never copy examples, v8 | Text chat, 2 runs: pass. **Voice pending** |

Live defects are added after real calls. Failed runs stay in calls.csv.
