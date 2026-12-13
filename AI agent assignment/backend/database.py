import os, sqlite3
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = Path(os.getenv("OPSFLOW_DB", ROOT / "data" / "opsflow.db"))
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

def now_iso():
    return datetime.now(timezone.utc).isoformat()

def get_conn():
    c = sqlite3.connect(DB_PATH, timeout=15)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    return c

def init_db():
    with get_conn() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS threads(id TEXT PRIMARY KEY,title TEXT NOT NULL,classification TEXT DEFAULT 'unclassified',confidence REAL DEFAULT 0,reasoning TEXT DEFAULT '',status TEXT DEFAULT 'gathering_context',created_at TEXT,updated_at TEXT);
        CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY AUTOINCREMENT,thread_id TEXT REFERENCES threads(id),sender_role TEXT,sender_name TEXT,content TEXT,metadata TEXT DEFAULT '{}',created_at TEXT);
        CREATE TABLE IF NOT EXISTS prds(id TEXT PRIMARY KEY,thread_id TEXT UNIQUE REFERENCES threads(id),version INTEGER DEFAULT 1,status TEXT DEFAULT 'draft',fields_json TEXT DEFAULT '{}',conflicts_json TEXT DEFAULT '[]',updated_at TEXT);
        CREATE TABLE IF NOT EXISTS prd_history(id INTEGER PRIMARY KEY AUTOINCREMENT,prd_id TEXT,version INTEGER,snapshot_json TEXT,note TEXT,created_at TEXT);
        CREATE TABLE IF NOT EXISTS tickets(id TEXT PRIMARY KEY,thread_id TEXT REFERENCES threads(id),ticket_type TEXT,title TEXT,summary TEXT,status TEXT DEFAULT 'open',assignee TEXT,artifacts_json TEXT DEFAULT '{}',created_at TEXT);
        CREATE TABLE IF NOT EXISTS audit_logs(id INTEGER PRIMARY KEY AUTOINCREMENT,thread_id TEXT REFERENCES threads(id),event_type TEXT,actor TEXT,details_json TEXT,latency_ms INTEGER DEFAULT 0,created_at TEXT);
        CREATE TABLE IF NOT EXISTS knowledge_base(id INTEGER PRIMARY KEY AUTOINCREMENT,category TEXT,title TEXT,content TEXT,tags TEXT);
        """)
        if c.execute("SELECT COUNT(*) FROM knowledge_base").fetchone()[0] == 0:
            c.executemany("INSERT INTO knowledge_base(category,title,content,tags) VALUES(?,?,?,?)", [
                ("compliance","Outbound calling policy","Sample demo policy allows outbound calls 09:00–19:00 IST. Do not bypass this restriction.","dialer,calling,7pm,19:00"),
                ("past_bug","Collections retry double count","Failed payment retry rows must not be included in settled collections totals; sum SUCCESS only.","dashboard,collection,ledger,failed,retry"),
                ("product","CRM wrap-up capabilities","CRM supports call recording and manual disposition tags; automatic summaries are not built.","crm,productivity,wrap-up,ai"),
                ("security","Webhook HMAC verification","Verify exact raw payload using HMAC-SHA256 and constant-time comparison. Never accept prefix-only signatures.","whatsapp,webhook,hmac,signature")
            ])
