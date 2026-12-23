# Airtel internet support voice agent (Mesa School case study)
An inbound Bolna agent for "my internet is not working" calls. Mock API and mock data. Not affiliated with or endorsed by Airtel.

Start with the [one-pager](one-pager/README.md). Then [flow](flow.md), [setup](setup.md), [eval set](eval.csv), [test log](calls.csv), [defects](defects.md).

```mermaid
flowchart LR
  C[Caller] --> S[Speech to text] --> L[LLM + Bolna.txt] --> T[Text to speech] --> C
  L --> V[verify_account] --> O[check_outage] --> N[run_line_test] --> R[raise_ticket, only after a clear yes]
  L --> H[Transfer Call to a person]
```

## Run the checks (Python 3, nothing to install)
```bash
python3 -m unittest discover -s tests
```
```bash
python3 check.py v1
```
`check.py` exits 2 (HOLD) until all 12 cases pass on real calls.

`src/policy.py` is an offline model of the call rules used for testing. It does **not** control the live agent. The tool files contain `<MESA_CLASS_KEY>`; the real key goes only into Bolna.
