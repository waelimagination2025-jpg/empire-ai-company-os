import sqlite3
from pathlib import Path
DB=Path('data/empire_os.db')
def connect():
    DB.parent.mkdir(parents=True,exist_ok=True); c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; c.execute('PRAGMA foreign_keys=ON'); return c
def init_db():
    with connect() as c:
        c.executescript("""
        PRAGMA foreign_keys=ON;
        CREATE TABLE IF NOT EXISTS companies(id INTEGER PRIMARY KEY,name TEXT NOT NULL,slug TEXT NOT NULL UNIQUE,created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS departments(id INTEGER PRIMARY KEY,company_id INTEGER NOT NULL,name TEXT NOT NULL,FOREIGN KEY(company_id) REFERENCES companies(id),UNIQUE(company_id,name));
        CREATE TABLE IF NOT EXISTS agents(id INTEGER PRIMARY KEY,company_id INTEGER NOT NULL,department_id INTEGER,name TEXT NOT NULL,role TEXT NOT NULL,capabilities TEXT NOT NULL DEFAULT '',autonomy_level INTEGER NOT NULL DEFAULT 1,active INTEGER NOT NULL DEFAULT 1,FOREIGN KEY(company_id) REFERENCES companies(id),FOREIGN KEY(department_id) REFERENCES departments(id));
        CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY,company_id INTEGER NOT NULL,title TEXT NOT NULL,description TEXT NOT NULL,risk TEXT NOT NULL DEFAULT 'low',status TEXT NOT NULL DEFAULT 'queued',result TEXT DEFAULT '',created_at TEXT DEFAULT CURRENT_TIMESTAMP,FOREIGN KEY(company_id) REFERENCES companies(id));
        CREATE TABLE IF NOT EXISTS workflows(id INTEGER PRIMARY KEY,company_id INTEGER NOT NULL,name TEXT NOT NULL,definition TEXT NOT NULL,FOREIGN KEY(company_id) REFERENCES companies(id));
        CREATE TABLE IF NOT EXISTS approvals(id INTEGER PRIMARY KEY,task_id INTEGER NOT NULL,decision TEXT NOT NULL DEFAULT 'pending',note TEXT DEFAULT '',created_at TEXT DEFAULT CURRENT_TIMESTAMP,FOREIGN KEY(task_id) REFERENCES tasks(id));
        CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY,company_id INTEGER,event TEXT NOT NULL,details TEXT NOT NULL,created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        """)
def log(company_id,event,details):
    with connect() as c: c.execute('INSERT INTO events(company_id,event,details) VALUES(?,?,?)',(company_id,event,str(details)[:6000]))
