from fastapi.testclient import TestClient
from app.main import app

def test_company_task_approval_flow(tmp_path,monkeypatch):
 monkeypatch.setattr('app.db.DB',tmp_path/'test.db')
 with TestClient(app) as c:
  co=c.post('/api/companies',json={'name':'Test Co','slug':'test-co'});assert co.status_code==200;cid=co.json()['id']
  low=c.post(f'/api/companies/{cid}/tasks',json={'title':'Draft report','description':'Prepare draft','risk':'low'});assert low.status_code==200
  tid=low.json()['id'];assert c.post(f'/api/tasks/{tid}/execute').status_code==200
  high=c.post(f'/api/companies/{cid}/tasks',json={'title':'Publish','description':'External publication','risk':'high'});htid=high.json()['id']
  assert c.post(f'/api/tasks/{htid}/execute').status_code==403
  assert c.post(f'/api/tasks/{htid}/approve',json={'decision':'approved','note':'Owner approved'}).status_code==200
  assert c.post(f'/api/tasks/{htid}/execute').status_code==200

def test_department_scoping(tmp_path,monkeypatch):
 monkeypatch.setattr('app.db.DB',tmp_path/'scope.db')
 with TestClient(app) as c:
  a=c.post('/api/companies',json={'name':'A','slug':'company-a'}).json()['id']
  b=c.post('/api/companies',json={'name':'B','slug':'company-b'}).json()['id']
  dep=c.post(f'/api/companies/{a}/departments',json={'name':'Engineering'}).json()['id']
  bad=c.post(f'/api/companies/{b}/agents',json={'name':'Dev','role':'Developer','department_id':dep})
  assert bad.status_code==400
