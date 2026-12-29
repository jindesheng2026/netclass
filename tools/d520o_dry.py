# -*- coding: utf-8 -*-
import sqlite3, os, json, re, random
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
TAG=re.compile(r"题型\s*[0-9一二三四五六七八九]|巩固训练|题组\s*[0-9一二三四五六七八九]|能力提升|拓展提升|基础过关|课堂练习|专项训练|随堂练习|课后作业|变式训练|拓展延伸|例题|👉|页\s*\d+|第\s*\d+\s*题|考点\s*\d")
TAIL_PAD=re.compile(r"[ ：:，,、。.）)】\s]+$")
def strip_opt(o):
    o=o or ""
    while True:
        m=TAG.search(o)
        if not m: break
        o=o[:m.start()].rstrip(" ：:，,、。.）)】")
    return o
rows=con.execute("""SELECT q.id,q.options FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.flag='opt_resid' AND f.active=1 AND q.pickable=1""").fetchall()
fixed=0; empty_opt=0; still=0; optcnt=0; changed=0
random.seed(215)
samples=[]
for r in rows:
    try: opts=json.loads(r["options"] or "[]")
    except: opts=[]
    if not isinstance(opts,list) or len(opts)<2: continue
    new=[]; ch=False
    for o in opts:
        c=strip_opt(str(o or ""))
        if c!=(o or ""): ch=True
        if not c.strip(): empty_opt+=1
        new.append(c)
    if ch:
        fixed+=1
        if any(TAG.search(x or "") for x in new): still+=1
        if len(new)!=len(opts): pass
        if len(samples)<20: samples.append((r["id"],opts,new))
print("总",len(rows),"可剥尾",fixed,"剥后空选项",empty_opt,"剥后仍含TAG",still)
for qid,opts,new in samples:
    print("#%d"%qid)
    for a,b in zip(opts,new):
        if a!=b: print("  旧:%s\n  新:%s"%(a[:46],b[:30]))
con.close()
