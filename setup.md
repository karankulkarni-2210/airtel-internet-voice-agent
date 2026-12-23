# Bolna setup, one gate at a time

| Gate | Do | See this before moving on |
|---|---|---|
| 1 | Agent Studio: new inbound agent. Paste Bolna.txt as the prompt | Prompt saved |
| 2 | Put the Hindi greeting in the Welcome field only: “नमस्ते, एयरटेल इंटरनेट सपोर्ट में आपका स्वागत है। मैं आरोग्या हूँ, आपकी वर्चुअल असिस्टेंट। कृपया सिर्फ़ टेस्ट की जानकारी दें। मैं आपकी कैसे मदद कर सकती हूँ?” Bolna.txt already leaves it out | Greeting plays once |
| 3 | Languages: English and Hindi. Switching: "requested or auto detected" | Both languages listed |
| 4 | Tools > Write manually: paste the 4 files from tools/. Replace `<MESA_CLASS_KEY>` in Bolna only (assignment p. 5). Keep one "Bearer " | 4 tools saved |
| 5 | Add the built-in Transfer Call to a number the exam team approves. Never use a mock account number | Tool saved |
| 6 | Chat test: Kiran, say no to the recap | No raise_ticket in Call History |
| 7 | Web Call: T01, then T12 | One raise_ticket; spoken ID matches the response |
| 8 | Share link: open in a private window and finish a call | Works while signed out |

**Values in use:** LLM OpenAI gpt-5.4-mini (low verbosity, low reasoning effort, 250 tokens). Speech to text Deepgram nova-3 for both languages. Voice ElevenLabs Turbo v2.5: Anika Clear, Warm and Professional (Hindi), Anika Gentle Medical Support (English), speed 0.9, stability 0.75. Ambient noise None. Test in Safari. Hinglish by default (Hindi setting) plus English, switching when requested or auto detected. Bolna shows $0.06 a minute. Max call 600 s; "Are you still there?" after 15 s of silence; hangup after 30 s, so the cable check has time.

**If replies are slow:** the prompt is about 1,040 words. Read LLM first-token time in Call History before cutting anything.
**If it cuts you off while you say digits:** raise Endpointing in small steps from 400 ms.
**T10:** duplicate the agent and put a made-up key in the copy only. **T09:** no slow record exists, so note the real tool time and say that a forced delay was not tested.
**Transfer:** a web call may not be able to connect a transfer. Log "asked for", "started" and "connected" separately.
