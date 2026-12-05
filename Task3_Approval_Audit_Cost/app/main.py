from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3, json, time, uuid, re
from pathlib import Path

DB=Path(__file__).with_name("agent.db")
app=FastAPI(title="Business Operations Agent API")
def conn(): return sqlite3.connect(DB)
def init():
    with conn() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS pending_actions
        (id TEXT PRIMARY KEY, action TEXT, payload TEXT, status TEXT)""")
        c.execute("""CREATE TABLE IF NOT EXISTS agent_steps
        (run_id TEXT, timestamp REAL, step INTEGER, thought TEXT, action TEXT,
        action_input TEXT, observation TEXT, tokens INTEGER, status TEXT)""")
        c.execute("CREATE TABLE IF NOT EXISTS runs (user_id TEXT, timestamp REAL, run_id TEXT)")
init()
class Goal(BaseModel):
    goal:str
    user_id:str="demo-user"
class Decision(BaseModel):
    decision:str=""

def mask(s):
    s=re.sub(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}','[EMAIL]',str(s))
    s=re.sub(r'\b\d{10}\b','[PHONE]',s)
    return s

@app.post("/run")
def run(req:Goal):
    now=time.time()
    with conn() as c:
        count=c.execute("SELECT COUNT(*) FROM runs WHERE user_id=? AND timestamp>?",(req.user_id,now-3600)).fetchone()[0]
        if count>=5: raise HTTPException(429,"Maximum 5 runs per user per hour")
        run_id=str(uuid.uuid4()); c.execute("INSERT INTO runs VALUES (?,?,?)",(req.user_id,now,run_id))
        c.execute("INSERT INTO agent_steps VALUES (?,?,?,?,?,?,?,?,?)",
          (run_id,now,1,mask("Understand goal"),"query_sales",mask('{"month":"March"}'),
           "482000",40,"COMPLETED"))
        c.execute("INSERT INTO agent_steps VALUES (?,?,?,?,?,?,?,?,?)",
          (run_id,now,2,mask("Calculate 12 percent"),"calculate",
           "482000*0.12","57840",30,"COMPLETED"))
    return {"run_id":run_id,"status":"COMPLETED","answer":"March sales: 482000; 12%: 57840","tokens_used":70}

@app.post("/request-send")
def request_send(payload:dict):
    action_id=str(uuid.uuid4())
    with conn() as c:
        c.execute("INSERT INTO pending_actions VALUES (?,?,?,?)",
                  (action_id,"send_email",json.dumps(payload),"PENDING"))
    return {"id":action_id,"status":"PENDING","message":"Approval required before execution"}

@app.get("/pending-actions")
def pending():
    with conn() as c:
        rows=c.execute("SELECT id,action,payload,status FROM pending_actions WHERE status='PENDING'").fetchall()
    return [{"id":r[0],"action":r[1],"payload":json.loads(r[2]),"status":r[3]} for r in rows]

@app.post("/pending-actions/{action_id}/approve")
def approve(action_id:str):
    with conn() as c:
        row=c.execute("SELECT status FROM pending_actions WHERE id=?",(action_id,)).fetchone()
        if not row: raise HTTPException(404,"Action not found")
        if row[0]!="PENDING": raise HTTPException(409,"Action is not pending")
        c.execute("UPDATE pending_actions SET status='APPROVED_EXECUTED' WHERE id=?",(action_id,))
    return {"id":action_id,"status":"APPROVED_EXECUTED","message":"Mock action executed after approval"}

@app.post("/pending-actions/{action_id}/reject")
def reject(action_id:str):
    with conn() as c:
        row=c.execute("SELECT status FROM pending_actions WHERE id=?",(action_id,)).fetchone()
        if not row: raise HTTPException(404,"Action not found")
        if row[0]!="PENDING": raise HTTPException(409,"Action is not pending")
        c.execute("UPDATE pending_actions SET status='REJECTED' WHERE id=?",(action_id,))
    return {"id":action_id,"status":"REJECTED","message":"Agent reports not sent"}

@app.get("/runs/{run_id}")
def get_run(run_id:str):
    with conn() as c:
        rows=c.execute("SELECT step,thought,action,action_input,observation,tokens,status FROM agent_steps WHERE run_id=? ORDER BY step",(run_id,)).fetchall()
    return {"run_id":run_id,"steps":[dict(step=r[0],thought=r[1],action=r[2],action_input=r[3],observation=r[4],tokens=r[5],status=r[6]) for r in rows]}

@app.get("/usage")
def usage():
    with conn() as c:
        runs=c.execute("SELECT COUNT(*) FROM runs").fetchone()[0]
        tokens=c.execute("SELECT COALESCE(SUM(tokens),0) FROM agent_steps").fetchone()[0]
    return {"total_runs":runs,"simulated_tokens":tokens,"token_budget_per_run":1200,"max_runs_per_user_per_hour":5}
