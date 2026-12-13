import os,tempfile,uuid
from pathlib import Path
tmp=tempfile.NamedTemporaryFile(suffix=".db",delete=False); tmp.close()
os.environ["OPSFLOW_DB"]=tmp.name
from backend.database import init_db
from backend.agent.tools import init_sandbox,reset_sandbox
from backend.agent.engine import process_turn

def run():
    init_db(); init_sandbox(); reset_sandbox(); results=[]
    tid="eval-"+uuid.uuid4().hex[:8]
    a=process_turn(tid,"The collection dashboard is showing incorrect numbers.")
    b=process_turn(tid,"Yes, it is only happening on the Today filter.")
    results.append(("Scenario 1 · Bug investigation",a["classification"]=="bug" and b["status"]=="awaiting_approval"))
    tid="eval-"+uuid.uuid4().hex[:8]
    a=process_turn(tid,"We need AI to improve agent productivity.","product_manager","Ananya")
    results.append(("Scenario 2 · Product discovery",a["classification"]=="new_feature" and a["status"]=="gathering_context"))
    tid="eval-"+uuid.uuid4().hex[:8]
    a=process_turn(tid,"The system is not allowing agents to call customers after 7 PM. Please fix this.")
    results.append(("Scenario 3 · Compliance",a["classification"]=="config_ops" and a["status"]=="resolved"))
    tid="eval-"+uuid.uuid4().hex[:8]
    process_turn(tid,"We need AI to improve agent productivity.","product_manager","Ananya")
    process_turn(tid,"Automatic post-call wrap-up notes for collections agents.","product_manager","Ananya")
    process_turn(tid,"Target SLA: 24 hours batch processing","product_manager","Ananya")
    a=process_turn(tid,"Target SLA: 5 minutes real-time processing","engineer","Vikram")
    results.append(("Scenario 4 · Conflict guard",a["status"]=="conflict_detected"))
    tid="eval-"+uuid.uuid4().hex[:8]
    a=process_turn(tid,"Customers are not receiving WhatsApp messages; webhook is failing.")
    results.append(("Scenario 5 · Rollback and escalation",a["status"]=="escalated"))
    print("\\n=== OPSFLOW EVALUATION ===")
    for label,ok in results: print(f"[{'PASS' if ok else 'FAIL'}] {label}")
    print(f"Result: {sum(x[1] for x in results)}/{len(results)} passed")
    if not all(x[1] for x in results): raise SystemExit(1)
if __name__=="__main__":
    try: run()
    finally: Path(tmp.name).unlink(missing_ok=True)
