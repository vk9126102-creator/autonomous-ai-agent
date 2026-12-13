# Decision Log
- FastAPI + SQLite + vanilla JS chosen for a light macOS setup.
- Local deterministic reasoning chosen so all required scenarios run without API keys or network access.
- Sandbox database and source files kept separate from the app database.
- Multi-turn history persisted to avoid repeated questions.
- PRD values include owners and version snapshots; conflicting values create conflict records rather than overwriting.
- Sandbox SQL is read-only. File access is constrained to sandbox.
- Candidate patches are tested; failed security change is rolled back.
- Local review tickets are used instead of falsely claiming to create GitHub PRs.
- Rejected arbitrary model-generated shell/SQL and production mutation due to safety and authorization risks.
