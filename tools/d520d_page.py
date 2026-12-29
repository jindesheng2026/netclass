# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
IMG=qa.IMG_RE
# 尾页码：第X页共Y页 / 尾孤立页 / 数字.页
PAGETAIL=re.compile(r'(第\s*\d+\s*页\s*共\s*\d+\s*页|[．.。，,；;:\s]*页)\s*$')
trail=[]
for r in rows:
    a=(r["answer"] or "").strip()
    if not a or IMG.search(a): continue
    m=PAGETAIL.search(a)
    if not m: continue
    body=a[:m.start()].strip()
    nb=IMG.sub("",body).strip()
    if len(nb)>=2: trail.append((r,body,a))
print("尾页码可截断:",len(trail))
random.seed(3)
for r,body,a in random.sample(trail,min(24,len(trail))):
    print("\n#%d [%s] 原答:[%s] 截后:[%s]"%(r["id"],r["qtype"],a[:24],body[:20]))
    print("  干:",(r["stem"] or "").replace("\n"," ")[:42])
con.close()
