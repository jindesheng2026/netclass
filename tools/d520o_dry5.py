# -*- coding: utf-8 -*-
import sqlite3, os, json, re
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
TAG=re.compile(r"题型\s*[0-9一二三四五六七八九十]+|巩固训练|题组\s*[0-9一二三四五六七八九十]+|能力提升|拓展提升|基础过关|课堂练习|专项训练|随堂练习|课后作业|变式训练|拓展延伸|例题|👉|页\s*\d+|第\s*\d+\s*题|考点\s*\d")
CHAP=re.compile(r"\s\d+(?:[.．·]\d+)+\s*《?[一-龥][^【】《》]*》?\s*$")
CHAP_LOOSE=re.compile(r"\s\d+[.．·]\d+\s*《?[一-龥][一-龥【】IMG]*")
def strip_opt(o):
    o=o or ""
    for _ in range(3):
        m=TAG.search(o)
        if m: o=o[:m.start()].rstrip(" ：:，,、。.）)】"); continue
        m=CHAP.search(o)
        if m: o=o[:m.start()].rstrip(" ：:，,、。.）)】"); continue
        break
    return o
def residual(x):
    if TAG.search(x) or CHAP.search(x) or CHAP_LOOSE.search(x): return True
    return False
rows=con.execute("""SELECT q.id,q.resource_id,q.options FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.flag='opt_resid' AND f.active=1 AND q.pickable=1""").fetchall()
fix=keep=0; kl=[]
for r in rows:
    try: opts=json.loads(r["options"] or "[]")
    except: opts=[]
    if not isinstance(opts,list) or len(opts)<2: continue
    new=[strip_opt(str(o or "")) for o in opts]
    if any(not x.strip() for x in new): continue
    if new==[str(x or "") for x in opts]: continue
    if any(residual(x) for x in new): keep+=1; kl.append((r["id"],new))
    else: fix+=1
print("可补剥",fix,"仍留档",keep)
for qid,new in kl: print("  留 #%d %s"%(qid,[b[:26] for b in new]))
con.close()
