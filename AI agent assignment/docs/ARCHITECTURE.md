# Architecture
Browser → FastAPI → agent engine → constrained sandbox tools → SQLite state → dashboard inspector.

The API stores every message, reloads thread history, makes a classification/next-step decision, persists the result, and returns a response. The inspector reads thread, PRD, ticket and audit state from `/api/state/{thread_id}`.

SQLite stores threads, messages, PRD fields, version snapshots, conflicts, tickets, audit events and knowledge-base entries. Sample transactions are stored in a separate sandbox database.

The local decision engine is deterministic for reproducible demos. Tools can inspect logs, search the knowledge base, read sandbox files, issue a single SELECT in read-only mode, apply one narrow sample patch, and run tests. Failed webhook patch is rolled back after security tests fail.

Human approval is required. The app has no production deployment action.
