import sys, sqlite3, re
sys.path.insert(0,r'E:\jin\netclass')
import importlib.util
spec=importlib.util.spec_from_file_location('fd',r'E:\jin\netclass\tools\fix_deg_o.py'); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=60); c.text_factory=str; cur=c.cursor()
for qid in (477843,125497,736322):
    stem,ana,sub=cur.execute("select q.stem,q.analysis,r.subject from questions q join resources r on r.id=q.resource_id where q.id=?",(qid,)).fetchone()
    ns,_=m.fix_text(stem,sub); na,_=m.fix_text(ana,sub)
    for a,b in zip(re.split(r'(?<=[。；\n])',stem),re.split(r'(?<=[。；\n])',ns)):
        if a!=b: print(qid,'题干',a[:90],'=>',b[:90])
    for a,b in zip(re.split(r'(?<=[。；\n])',ana or ''),re.split(r'(?<=[。；\n])',na or '')):
        if a!=b: print(qid,'解析',a[:90],'=>',b[:90])
