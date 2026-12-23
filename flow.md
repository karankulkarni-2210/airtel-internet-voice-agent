# Call flow

| State | Moves on when | Goes to | Cancels |
|---|---|---|---|
| Greeting | Caller describes the problem | Verify | |
| Verify | Mobile read back, last 4 given, `verified: true` | Data check | |
| Verify | Two failures in total (wrong digits or unknown number) | Offer a person | All account facts |
| Data check | `data_left_gb` is 0 | Say plan date, offer a person | Outage check, line test |
| Data check | Data left | Outage check | |
| Outage check | `outage: true` | Say cause and fix time, end | Line test |
| Outage check | `outage: false`, still down | Line test | |
| Line test | `fault` | Self-fix, then wait | |
| Line test | `ok`, still down | Recap | |
| Self-fix | It worked | Close | Ticket |
| Self-fix | Still down | Recap | |
| Recap | Clear yes to this exact recap | One ticket | |
| Recap | No, silence, "yes, but wait", or any change | Ask, then a new recap | The earlier yes |
| Ticket | `created: true` | Read ID and SLA | More tickets |
| Ticket | Unclear result | Say so, offer a person | Retry |

**Any state:** caller asks for a person > two-line summary > Transfer Call. This cancels a pending ticket.
**Any state:** caller gives a different mobile > forget the account and verify again. The failure count stays.
**Endings:** restored, informed (outage or data), ticketed, transferred, offered a person, refused politely.
