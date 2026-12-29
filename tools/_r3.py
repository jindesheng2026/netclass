import sys, os, json, sqlite3, re
sys.path.insert(0,r'E:\jin\netclass')
import importlib.util
spec=importlib.util.spec_from_file_location('fd',r'E:\jin\netclass\tools\fix_deg_o.py'); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
ids=[291411,477843,1054153,1063001,1103885,737944]
rows=cur.execute("select q.id,q.stem,q.analysis,q.subject from questions q where q.id in (%s)"%','.join('?'*len(ids)),ids).fetchall()
for qid,stem,ana,sub in rows:
    ns,n=m.fix_text(stem,sub); na,k=m.fix_text(ana,sub)
    if n:
        for a,b in zip(re.split(r'(?<=[。；\n])',stem), re.split(r'(?<=[。；\n])',ns)):
            if a!=b: print(qid,'题干:',a[:60],' => ',b[:60])
    if k: print(qid,'解析 改动',k,'处')
