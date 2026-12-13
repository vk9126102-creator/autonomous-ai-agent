import sqlite3, subprocess, sys
from pathlib import Path
from backend.database import ROOT

SANDBOX = ROOT / "sandbox"
DB = SANDBOX / "data" / "collections.db"

def init_sandbox():
    DB.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB) as c:
        c.execute("CREATE TABLE IF NOT EXISTS transactions(id INTEGER PRIMARY KEY,tx_date TEXT,amount REAL,status TEXT)")
        if c.execute("SELECT COUNT(*) FROM transactions").fetchone()[0] == 0:
            c.executemany("INSERT INTO transactions(tx_date,amount,status) VALUES(?,?,?)", [
                ("2026-12-12",50000,"SUCCESS"),("2026-12-12",74500,"SUCCESS"),
                ("2026-12-12",17500,"FAILED"),("2026-12-10",40000,"SUCCESS")])

def search_knowledge_base(q):
    from backend.database import get_conn
    words = [w.lower().strip(".,?!:;") for w in q.split() if len(w)>2]
    with get_conn() as c: rows=c.execute("SELECT category,title,content,tags FROM knowledge_base").fetchall()
    hits=[]
    for r in rows:
        s=sum(w in f"{r['title']} {r['content']} {r['tags']}".lower() for w in words)
        if s: hits.append({"category":r["category"],"title":r["title"],"content":r["content"],"score":s})
    return sorted(hits,key=lambda x:x["score"],reverse=True)[:5]

def inspect_logs(keyword=""):
    p=SANDBOX/"logs"/"app.log"
    if not p.exists(): return []
    lines=p.read_text().splitlines()
    return [x for x in lines if keyword.lower() in x.lower()] if keyword else lines[-20:]

def read_sandbox_file(rel):
    base=SANDBOX.resolve(); p=(SANDBOX/rel).resolve()
    if base not in p.parents or not p.is_file(): raise ValueError("Sandbox path denied")
    return p.read_text()

def query_sandbox_db(sql):
    s=sql.strip()
    if not s.lower().startswith("select") or ";" in s.rstrip(";"):
        return {"error":"RBAC: only one read-only SELECT statement allowed"}
    try:
        with sqlite3.connect(f"file:{DB}?mode=ro",uri=True) as c:
            cur=c.execute(s); return {"columns":[d[0] for d in cur.description or []],"rows":cur.fetchall()}
    except sqlite3.Error as e: return {"error":str(e)}

def run_tests():
    p=subprocess.run([sys.executable,"-m","unittest","tests.test_sandbox","-v"],cwd=ROOT,capture_output=True,text=True,timeout=20)
    return {"passed":p.returncode==0,"output":p.stdout+p.stderr}

def patch_dashboard():
    p=SANDBOX/"app"/"dashboard.py"; old=p.read_text()
    bad="WHERE tx_date = '2026-12-12'"
    good="WHERE tx_date = '2026-12-12' AND status = 'SUCCESS'"
    if good in old: return {"changed":False,"message":"Already patched"}
    if old.count(bad)!=1: return {"changed":False,"message":"Patch anchor mismatch"}
    p.write_text(old.replace(bad,good))
    return {"changed":True,"message":"Added SUCCESS filter in sandbox"}

def attempt_bad_webhook_patch():
    p=SANDBOX/"app"/"whatsapp.py"; original=p.read_text()
    unsafe=original.replace("return hmac.compare_digest(expected, signature_header.strip())",
                            "return signature_header.startswith('sha256=')  # intentionally unsafe")
    if unsafe==original: return {"passed":False,"rolled_back":True,"output":"Patch anchor missing"}
    p.write_text(unsafe)
    proc=subprocess.run([sys.executable,"-m","unittest","tests.test_sandbox.WebhookTests","-v"],cwd=ROOT,capture_output=True,text=True,timeout=20)
    passed=proc.returncode==0
    if not passed: p.write_text(original)
    return {"passed":passed,"rolled_back":not passed,"output":proc.stdout+proc.stderr}

def reset_sandbox():
    (SANDBOX/"app"/"dashboard.py").write_text(DASHBOARD_SOURCE)
    (SANDBOX/"app"/"whatsapp.py").write_text(WHATSAPP_SOURCE)
    if DB.exists(): DB.unlink()
    init_sandbox()

DASHBOARD_SOURCE = """from pathlib import Path
import sqlite3
DB_PATH = Path(__file__).resolve().parents[1] / "data" / "collections.db"
def get_collection_summary(date_filter="today"):
    with sqlite3.connect(DB_PATH) as c:
        if date_filter == "today":
            row=c.execute("SELECT COALESCE(SUM(amount),0),COUNT(*) FROM transactions WHERE tx_date = '2026-12-12'").fetchone()
        else:
            row=c.execute("SELECT COALESCE(SUM(amount),0),COUNT(*) FROM transactions WHERE status='SUCCESS'").fetchone()
    return {"range":date_filter,"total_collected_inr":round(row[0],2),"transaction_count":row[1]}
"""
WHATSAPP_SOURCE = """import hashlib, hmac
def verify_webhook_signature(payload: bytes, signature_header: str, secret: str) -> bool:
    if not signature_header or not signature_header.startswith("sha256="): return False
    expected="sha256="+hmac.new(secret.encode(),payload,hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected,signature_header.strip())
"""
