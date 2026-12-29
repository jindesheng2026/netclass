# -*- coding: utf-8 -*-
import sqlite3, os, json, re, collections
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id,q.options FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.flag='opt_resid' AND f.active=1 AND q.pickable=1""").fetchall()
TAG=re.compile(r"题型\s*[0-9一二三四五六七八九]|巩固训练|题组\s*[0-9一二三四五六七八九]|👉|页\s*\d+|第\s*\d+\s*题|考点\s*\d|能力提升|拓展提升|基础过关|同步练习")
n=0; hit_q=0; tagc=collections.Counter(); per=collections.Counter()
for r in rows:
    try: opts=json.loads(r["options"] or "[]")
    except: opts=[]
    if not isinstance(opts,list) or len(opts)<2: continue
    qhit=False
    for i,o in enumerate(opts):
        m=TAG.search(o or "")
        if m:
            qhit=True; per[i]+=1
            tagc[m.group(0)[:6]]+=1
    if qhit: hit_q+=1
print("总",len(rows),"命中栏目词",hit_q)
print("选项位置分布:",dict(per))
print("残文类型:",tagc.most_common(15))
con.close()
