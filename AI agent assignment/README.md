# OpsFlow — Autonomous AI Product & Engineering Agent

Local-first working demo for the AI Engineering assignment.

## Run on macOS / VS Code
Open this folder in VS Code → Terminal → New Terminal:

```bash
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
uvicorn backend.main:app --reload
```

Open http://127.0.0.1:8000

No API key is required. The deterministic local agent supports all five assignment demo flows. This build uses no external services and no real calls/messages. `.env` is optional and must not be committed.

## Tests / evaluation
```bash
python -m unittest discover -s tests -v
python evals/run_evals.py
```
The evaluation runner should show PASS for all five scenarios.

## Demonstration scenarios
1. Dashboard mismatch: inspects logs and ledger, asks whether Today is affected, applies a narrow sandbox-only patch, runs tests and creates a human-review ticket.
2. Vague AI productivity request: asks what work is slow, captures requirements and creates a versioned PRD.
3. 7 PM calling restriction: checks sample policy and classifies it as intentional compliance behavior; never bypasses it.
4. Stakeholder conflict: preserves the original SLA and records a conflict instead of overwriting.
5. Webhook failure: demonstrates an unsafe candidate patch failing security tests, rolls back, and escalates.

## Safety and limitations
- Sandbox uses synthetic sample data. No production system is connected or changed.
- Tickets are local SQLite records, not real GitHub pull requests.
- No real outbound calls or WhatsApp messages are placed/sent.
- Demo 09:00–19:00 IST policy is assignment data, not legal advice; verify current requirements before production use.
- The local reasoning engine is scenario-oriented, not a general autonomous software engineer.
- UI role selection is for demonstration, not enterprise authentication/RBAC.
- No live Jira, GitHub, CRM, WhatsApp, telephony, SSO, or deployment integration is configured.
- Record your own short demo video for submission.

## Structure
`backend/` API, persistence and agent; `sandbox/` synthetic application and tools; `frontend/` dashboard; `tests/` unit tests; `evals/` scenario evaluations; `docs/` architecture, decisions and limitations.
