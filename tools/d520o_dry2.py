# -*- coding: utf-8 -*-
import sqlite3, os, json, re, random
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
TAG=re.compile(r"题型\s*[0-9一二三四五六七八九]|巩固训练|题组\s*[0-9一二三四五六七八九]|能力提升|拓展提升|基础过关|课堂练习|专项训练|随堂练习|课后作业|变式训练|拓展延伸|例题|👉|页\s*\d+|第\s*\d+\s*题|考点\s*\d")
CHAP=re.compile(r"\s\d+(?:\.\d+)+\s*《?[一-龥][^【】《》]*》?\s*$")
def strip_opt(o):
    o=o or ""
    for _ in range(3):
        m=TAG.search(o)
        if m: o=o[:m.start()].rstrip(" ：:，,、。.）)】"); continue
        m=CHAP.search(o)
        if m: o=o[:m.start()].rstrip(" ：:，,、。.）)】"); continue
        break
    return o
rows=con.execute("""SELECT q.id,q.options FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.flag='opt_resid' AND f.active=1 AND q.pickable=1""").fetchall()
fixed=0; empty=0; still=0; samples=[]
for r in rows:
    try: opts=json.loads(r["options"] or "[]")
    except: opts=[]
    if not isinstance(opts,list) or len(opts)<2: continue
    new=[strip_opt(str(o or "")) for o in opts]
    if new!=[str(x or "") for x in opts]:
        fixed+=1
        if any(not x.strip() for x in new): empty+=1
        if any(TAG.search(x) or CHAP.search(x) for x in new): still+=1
        if len(samples)<18: samples.append((r["id"],opts,new))
print("可剥尾",fixed,"空选项",empty,"残留",still)
for qid,opts,new in samples:
    print("#%d"%qid)
    for a,b in zip(opts,new):
        if a!=b: print("  旧:%s\n  新:%s"%(a[:44],b[:30]))
con.close()
