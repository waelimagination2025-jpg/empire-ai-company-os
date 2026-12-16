from pathlib import Path
import os,secrets
from fastapi import FastAPI,HTTPException,Request
from fastapi.responses import HTMLResponse,JSONResponse
from app.db import init_db,connect,log
from app.schemas import CompanyIn,DepartmentIn,AgentIn,TaskIn,ApprovalIn,WorkflowIn
app=FastAPI(title='EMPIRE AI COMPANY OS',version='0.1.0',description='Controlled multi-company AI workforce MVP')
@app.middleware("http")
async def require_owner_token(request:Request,call_next):
 if request.url.path.startswith("/api/") and request.url.path!="/api/health":
  configured=os.environ.get("EMPIRE_OS_OWNER_TOKEN","")
  supplied=request.headers.get("x-owner-token","")
  if not configured:
   return JSONResponse(status_code=503,content={"detail":"Owner access is disabled until EMPIRE_OS_OWNER_TOKEN is configured"})
  if not secrets.compare_digest(supplied,configured):
   return JSONResponse(status_code=401,content={"detail":"Valid owner token required"})
 return await call_next(request)
@app.on_event('startup')
def startup(): init_db()
@app.get('/')
def home(): return HTMLResponse((Path(__file__).parent/'static'/'index.html').read_text())
@app.get('/api/health')
def health(): return {'status':'ok','product':'EMPIRE AI COMPANY OS','version':'0.1.0'}
@app.get('/api/companies')
def companies():
 with connect() as c:return [dict(x) for x in c.execute('SELECT * FROM companies ORDER BY id DESC')]
@app.post('/api/companies')
def create_company(d:CompanyIn):
 try:
  with connect() as c:cur=c.execute('INSERT INTO companies(name,slug) VALUES(?,?)',(d.name,d.slug)); cid=cur.lastrowid
 except Exception as e: raise HTTPException(409,str(e))
 log(cid,'company_created',d.model_dump());return {'id':cid,**d.model_dump()}
@app.get('/api/companies/{cid}/departments')
def departments(cid:int):
 with connect() as c:
  if not c.execute('SELECT id FROM companies WHERE id=?',(cid,)).fetchone():raise HTTPException(404,'Company not found')
  return [dict(x) for x in c.execute('SELECT * FROM departments WHERE company_id=?',(cid,))]
@app.post('/api/companies/{cid}/departments')
def add_department(cid:int,d:DepartmentIn):
 with connect() as c:
  if not c.execute('SELECT id FROM companies WHERE id=?',(cid,)).fetchone():raise HTTPException(404,'Company not found')
  try:cur=c.execute('INSERT INTO departments(company_id,name) VALUES(?,?)',(cid,d.name))
  except Exception as e:raise HTTPException(409,str(e))
  did=cur.lastrowid
 log(cid,'department_created',d.model_dump());return {'id':did,'company_id':cid,'name':d.name}
@app.get('/api/companies/{cid}/agents')
def agents(cid:int):
 with connect() as c:return [dict(x) for x in c.execute('SELECT * FROM agents WHERE company_id=?',(cid,))]
@app.post('/api/companies/{cid}/agents')
def add_agent(cid:int,d:AgentIn):
 with connect() as c:
  if not c.execute('SELECT id FROM companies WHERE id=?',(cid,)).fetchone():raise HTTPException(404,'Company not found')
  if d.department_id and not c.execute('SELECT id FROM departments WHERE id=? AND company_id=?',(d.department_id,cid)).fetchone():raise HTTPException(400,'Department must belong to this company')
  cur=c.execute('INSERT INTO agents(company_id,department_id,name,role,capabilities,autonomy_level) VALUES(?,?,?,?,?,?)',(cid,d.department_id,d.name,d.role,d.capabilities,d.autonomy_level)); aid=cur.lastrowid
 log(cid,'agent_registered',d.model_dump());return {'id':aid,'company_id':cid,**d.model_dump()}
@app.get('/api/companies/{cid}/tasks')
def tasks(cid:int):
 with connect() as c:return [dict(x) for x in c.execute('SELECT * FROM tasks WHERE company_id=? ORDER BY id DESC',(cid,))]
@app.post('/api/companies/{cid}/tasks')
def add_task(cid:int,d:TaskIn):
 if d.risk not in ('low','medium','high','critical'):raise HTTPException(400,'risk must be low, medium, high, or critical')
 with connect() as c:
  if not c.execute('SELECT id FROM companies WHERE id=?',(cid,)).fetchone():raise HTTPException(404,'Company not found')
  cur=c.execute('INSERT INTO tasks(company_id,title,description,risk) VALUES(?,?,?,?)',(cid,d.title,d.description,d.risk));tid=cur.lastrowid
  if d.risk in ('high','critical'):c.execute("INSERT INTO approvals(task_id) VALUES(?)",(tid,))
 log(cid,'task_created',{'task_id':tid,**d.model_dump()});return {'id':tid,'status':'awaiting_approval' if d.risk in ('high','critical') else 'queued'}
@app.post('/api/tasks/{tid}/approve')
def approve(tid:int,d:ApprovalIn):
 if d.decision not in ('approved','rejected'):raise HTTPException(400,'decision must be approved or rejected')
 with connect() as c:
  t=c.execute('SELECT * FROM tasks WHERE id=?',(tid,)).fetchone()
  if not t:raise HTTPException(404,'Task not found')
  if t['risk'] not in ('high','critical'):raise HTTPException(400,'This task does not require an approval record')
  c.execute('UPDATE approvals SET decision=?,note=? WHERE task_id=?',(d.decision,d.note,tid));c.execute('UPDATE tasks SET status=? WHERE id=?',('approved' if d.decision=='approved' else 'rejected',tid))
 log(t['company_id'],'approval_decision',{'task_id':tid,**d.model_dump()});return {'task_id':tid,'decision':d.decision}
@app.post('/api/tasks/{tid}/execute')
def execute(tid:int):
 with connect() as c:
  t=c.execute('SELECT * FROM tasks WHERE id=?',(tid,)).fetchone()
  if not t:raise HTTPException(404,'Task not found')
  if t['risk'] in ('high','critical'):
   a=c.execute('SELECT decision FROM approvals WHERE task_id=?',(tid,)).fetchone()
   if not a or a['decision']!='approved':raise HTTPException(403,'Owner approval required before execution')
  result={'execution':'completed','mode':'deterministic_mvp','summary':f"Task accepted for controlled workflow: {t['title']}",'external_actions':False}
  c.execute("UPDATE tasks SET status='completed',result=? WHERE id=?",(str(result),tid))
 log(t['company_id'],'task_executed',{'task_id':tid,'result':result});return {'task_id':tid,**result}
@app.get('/api/workflows')
def workflows():
 with connect() as c:return [dict(x) for x in c.execute('SELECT * FROM workflows')]
@app.post('/api/companies/{cid}/workflows')
def add_workflow(cid:int,d:WorkflowIn):
 with connect() as c:
  if not c.execute('SELECT id FROM companies WHERE id=?',(cid,)).fetchone():raise HTTPException(404,'Company not found')
  cur=c.execute('INSERT INTO workflows(company_id,name,definition) VALUES(?,?,?)',(cid,d.name,d.definition));wid=cur.lastrowid
 log(cid,'workflow_created',d.model_dump());return {'id':wid,'company_id':cid,'name':d.name}
@app.get('/api/events')
def events():
 with connect() as c:return [dict(x) for x in c.execute('SELECT * FROM events ORDER BY id DESC LIMIT 250')]
