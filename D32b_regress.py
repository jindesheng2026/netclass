# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, re, random, collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config, app
from app import app as flask_app, render_q
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row

def ems(qid):
    r=db.execute("SELECT resource_id,stem,analysis,images FROM questions WHERE id=?",(qid,)).fetchone()
    if not r: return []
    rid=r['resource_id']; out=[]
    with flask_app.test_request_context('/'):
        for txt in (r['stem'],r['analysis']):
            html=render_q(txt,rid)
            for m in re.finditer(r'max-height:([\d.]+)em',html):
                out.append(float(m.group(1)))
    return out

for qid in (1258484,1731168):
    e=ems(qid)
    print('qid',qid,'图数',len(e),'min %.2f max %.2f'%(min(e),max(e)),
          '中位 %.2f'%sorted(e)[len(e)//2],
          '分布',dict(collections.Counter('%.2f'%x for x in e)))

# 抽卷分布
fr=[x['resource_id'] for x in db.execute(
    "SELECT DISTINCT resource_id FROM questions WHERE pickable=1 AND images<>'[]'")]
random.seed(7); sample=random.sample(fr,30)
buck=collections.Counter(); n=0
for rid in sample:
    rows=db.execute("SELECT stem,analysis FROM questions WHERE resource_id=?",(rid,)).fetchall()
    with flask_app.test_request_context('/'):
        for r in rows:
            for txt in (r['stem'],r['analysis']):
                for m in re.finditer(r'max-height:([\d.]+)em',render_q(txt,rid)):
                    x=float(m.group(1)); n+=1
                    buck['<0.95' if x<0.95 else '0.95-1.2' if x<1.2 else '1.2-1.6' if x<1.6 else '>1.6']+=1
print('抽样30卷 eq 图',n,'档分布',dict(buck))
db.close()
