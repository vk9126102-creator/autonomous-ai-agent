from pathlib import Path
import json
from fastapi import FastAPI,HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel,Field
from backend.database import init_db,get_conn
from backend.agent.engine import process_turn
from backend.agent.tools import init_sandbox

ROOT=Path(__file__).resolve().parent.parent
FRONT=ROOT/"frontend"
init_db(); init_sandbox()
app=FastAPI(title="OpsFlow — Autonomous AI Product & Engineering Agent",version="1.0")
app.mount("/static",StaticFiles(directory=str(FRONT)),name="static")

class ChatRequest(BaseModel):
    thread_id:str=Field(min_length=3,max_length=100)
    message:str=Field(min_length=1,max_length=10000)
    user_role:str="ops_user"
    user_name:str="Ops User"

@app.get("/")
def home(): return FileResponse(FRONT/"index.html")
@app.get("/api/health")
def health(): return {"status":"ok","sandbox":"ready"}
@app.post("/api/chat")
def chat(req:ChatRequest):
    try: return process_turn(req.thread_id,req.message,req.user_role,req.user_name)
    except ValueError as e: raise HTTPException(400,str(e))
@app.get("/api/state/{tid}")
def state(tid:str):
    with get_conn() as c:
        t=c.execute("SELECT * FROM threads WHERE id=?",(tid,)).fetchone()
        if not t: raise HTTPException(404,"Thread not found")
        msgs=[dict(x) for x in c.execute("SELECT * FROM messages WHERE thread_id=? ORDER BY id",(tid,))]
        p=c.execute("SELECT * FROM prds WHERE thread_id=?",(tid,)).fetchone()
        tickets=[dict(x) for x in c.execute("SELECT * FROM tickets WHERE thread_id=? ORDER BY created_at DESC",(tid,))]
        audits=[dict(x) for x in c.execute("SELECT * FROM audit_logs WHERE thread_id=? ORDER BY id DESC LIMIT 100",(tid,))]
    prd=None
    if p:
        prd=dict(p); prd["fields"]=json.loads(prd.pop("fields_json")); prd["conflicts"]=json.loads(prd.pop("conflicts_json"))
    return {"thread":dict(t),"messages":msgs,"prd":prd,"tickets":tickets,"audit_logs":audits}
