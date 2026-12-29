# -*- coding: utf-8 -*-
import os,sys,sqlite3,json
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
QIDS=[1964468,1946729,1948655,1963841,1947403,1291498,1947259,1949192,1245638,1921192,1898926]
out={}
for qid in QIDS:
    q=c.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    if not q: out[qid]='MISSING'; continue
    d=dict(q)
    for k in ('options','images'):
        if isinstance(d.get(k),str):
            try: d[k]=json.loads(d[k])
            except: pass
    g=c.execute('SELECT count(*) FROM golden_truth WHERE qid=?',(qid,)).fetchone()[0]
    a=c.execute('SELECT count(*) FROM answers WHERE question_id=?',(qid,)).fetchone()[0]
    m=c.execute('SELECT count(*) FROM manual_block WHERE qid=?',(qid,)).fetchone()[0]
    d['_guard']={'GT':g,'ANS':a,'MB':m}
    out[qid]=d
json.dump(out,open('scratch/D542/before.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
for qid,d in out.items():
    if isinstance(d,dict):
        print(qid,d['resource_id'],d['qtype'],'guard',d['_guard'],'images',d['images'])
c.close()
