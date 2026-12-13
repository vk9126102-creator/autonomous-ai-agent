from pathlib import Path
import sqlite3
DB_PATH = Path(__file__).resolve().parents[1] / "data" / "collections.db"
def get_collection_summary(date_filter="today"):
    with sqlite3.connect(DB_PATH) as c:
        if date_filter == "today":
            row=c.execute("SELECT COALESCE(SUM(amount),0),COUNT(*) FROM transactions WHERE tx_date = '2026-12-12' AND status = 'SUCCESS'").fetchone()
        else:
            row=c.execute("SELECT COALESCE(SUM(amount),0),COUNT(*) FROM transactions WHERE status='SUCCESS'").fetchone()
    return {"range":date_filter,"total_collected_inr":round(row[0],2),"transaction_count":row[1]}
