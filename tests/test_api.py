from fastapi.testclient import TestClient
from app.main import app

def test_company_task_approval_flow(tmp_path,monkeypatch):
 monkeypatch.setattr('app.db.DB',tmp_path/'test.db')
 monkeypatch.setenv('EMPIRE_OS_OWNER_TOKEN','synthetic-test-owner-token')
 with TestClient(app) as c:
  c.headers.update({'X-Owner-Token':'synthetic-test-owner-token'})
  co=c.post('/api/companies',json={'name':'Test Co','slug':'test-co'});assert co.status_code==200;cid=co.json()['id']
  low=c.post(f'/api/companies/{cid}/tasks',json={'title':'Draft report','description':'Prepare draft','risk':'low'});assert low.status_code==200
  tid=low.json()['id'];assert c.post(f'/api/tasks/{tid}/execute').status_code==200
  high=c.post(f'/api/companies/{cid}/tasks',json={'title':'Publish','description':'External publication','risk':'high'});htid=high.json()['id']
  assert c.post(f'/api/tasks/{htid}/execute').status_code==403
  assert c.post(f'/api/tasks/{htid}/approve',json={'decision':'approved','note':'Owner approved'}).status_code==200
  assert c.post(f'/api/tasks/{htid}/execute').status_code==200

def test_department_scoping(tmp_path,monkeypatch):
 monkeypatch.setattr('app.db.DB',tmp_path/'scope.db')
 monkeypatch.setenv('EMPIRE_OS_OWNER_TOKEN','synthetic-test-owner-token')
 with TestClient(app) as c:
  c.headers.update({'X-Owner-Token':'synthetic-test-owner-token'})
  a=c.post('/api/companies',json={'name':'A','slug':'company-a'}).json()['id']
  b=c.post('/api/companies',json={'name':'B','slug':'company-b'}).json()['id']
  dep=c.post(f'/api/companies/{a}/departments',json={'name':'Engineering'}).json()['id']
  bad=c.post(f'/api/companies/{b}/agents',json={'name':'Dev','role':'Developer','department_id':dep})
  assert bad.status_code==400


def test_api_fails_closed_without_owner_token(tmp_path,monkeypatch):
 monkeypatch.setattr('app.db.DB',tmp_path/'locked.db')
 monkeypatch.delenv('EMPIRE_OS_OWNER_TOKEN',raising=False)
 with TestClient(app) as c:
  assert c.get('/api/health').status_code==200
  assert c.get('/api/companies').status_code==503

def test_api_rejects_missing_or_wrong_owner_token(tmp_path,monkeypatch):
 monkeypatch.setattr('app.db.DB',tmp_path/'locked2.db')
 monkeypatch.setenv('EMPIRE_OS_OWNER_TOKEN','synthetic-test-owner-token')
 with TestClient(app) as c:
  assert c.get('/api/companies').status_code==401
  c.headers.update({'X-Owner-Token':'wrong-token'})
  assert c.get('/api/companies').status_code==401
