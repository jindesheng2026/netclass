# -*- coding: utf-8 -*-
import sqlite3, os, json, re, random
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
TAG=re.compile(r"题型\s*[0-9一二三四五六七八九]|巩固训练|题组\s*[0-9一二三四五六七八九]|能力提升|拓展提升|基础过关|👉|页\s*\d+|第\s*\d+\s*题|考点\s*\d")
def strip_opt(o):
    m=TAG.search(o or "")
    if m: return (o[:m.start()].rstrip(" ：:，,、。.）)"), o[m.start():])
    return (o, None)
rows=con.execute("""SELECT q.id,q.options FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.flag='opt_resid' AND f.active=1 AND q.pickable=1""").fetchall()
random.seed(211)
for r in random.sample(rows,20):
    try: opts=json.loads(r["options"] or "[]")
    except: opts=[]
    if not isinstance(opts,list): continue
    new=[]; cut=False
    for o in opts:
        c,t=strip_opt(o)
        if t: cut=True
        new.append(c)
    if cut:
        print("#%d"%r["id"])
        for a,b in zip(opts,new):
            if a!=b: print("  旧:%s"%a[:50]); print("  新:%s | 残:%s"%(b[:30],strip_opt(a)[1][:20]))
con.close()
