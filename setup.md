# Bolna setup, one gate at a time

| Gate | Do | See this before moving on |
|---|---|---|
| 1 | Agent Studio: new inbound agent. Paste Bolna.txt as the prompt | Prompt saved |
| 2 | Put the greeting in the Welcome field, then delete the quoted greeting from the prompt | Greeting plays once |
| 3 | Languages: English and Hindi. Switching: "requested or auto detected" | Both languages listed |
| 4 | Tools > Write manually: paste the 4 files from tools/. Replace `<MESA_CLASS_KEY>` in Bolna only (assignment p. 5). Keep one "Bearer " | 4 tools saved |
| 5 | Add the built-in Transfer Call to a number the exam team approves. Never use a mock account number | Tool saved |
| 6 | Chat test: Kiran, say no to the recap | No raise_ticket in Call History |
| 7 | Web Call: T01, then T12 | One raise_ticket; spoken ID matches the response |
| 8 | Share link: open in a private window and finish a call | Works while signed out |

**Starting values:** LLM gpt-4.1-mini, temperature 0.2, max tokens 150. English STT Deepgram nova-3. Hindi STT Sarvam saaras:v3. TTS ElevenLabs flash v2.5 or Sarvam bulbul:v3. All are on Bolna's flat-rate list (docs read 22 Dec). Max call 600 s; silence hangup 20 s, so the cable check has time.

**If replies are slow:** the prompt is about 1,040 words. Read LLM first-token time in Call History before cutting anything.
**If it cuts you off while you say digits:** raise endpointing in small steps from 250 ms.
**T10:** duplicate the agent and put a made-up key in the copy only. **T09:** no slow record exists, so note the real tool time and say that a forced delay was not tested.
**Transfer:** a web call may not be able to connect a transfer. Log "asked for", "started" and "connected" separately.
