import sys, sqlite3, re
sys.path.insert(0,r'E:\jin\netclass')
import importlib.util
spec=importlib.util.spec_from_file_location('fd',r'E:\jin\netclass\tools\fix_deg_o.py'); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=60); c.text_factory=str; cur=c.cursor()
stem,sub=cur.execute("select q.stem,r.subject from questions q join resources r on r.id=q.resource_id where q.id=477843").fetchone()
for mm in m.CTX.finditer(stem):
    print(repr(stem[max(0,mm.start()-25):mm.end()+5]))
print('---替换后差异---')
ns,_=m.fix_text(stem,sub)
import difflib
for i,s in enumerate(difflib.ndiff(stem,ns)):
    if s[0]!=' ': print(i,repr(s))
