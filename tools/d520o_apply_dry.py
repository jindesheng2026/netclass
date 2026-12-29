# -*- coding: utf-8 -*-
import sqlite3, os, json, re, datetime
ROOT=r"E:\jin\netclass"; sys_path=ROOT
import sys; sys.path.insert(0,ROOT)
import qa
DB=os.path.join(ROOT,"data","app.db")
TAG=re.compile(r"题型\s*[0-9一二三四五六七八九]|巩固训练|题组\s*[0-9一二三四五六七八九]|能力提升|拓展提升|基础过关|课堂练习|专项训练|随堂练习|课后作业|变式训练|拓展延伸|例题|👉|页\s*\d+|第\s*\d+\s*题|考点\s*\d")
CHAP=re.compile(r"\s\d+(?:[.．·]\d+)+\s*《?[一-龥][^【】《》]*》?\s*$")
def strip_opt(o):
    o=o or ""
    for _ in range(3):
        m=TAG.search(o)
        if m: o=o[:m.start()].rstrip(" ：:，,、。.）)】"); continue
        m=CHAP.search(o)
        if m: o=o[:m.start()].rstrip(" ：:，,、。.）)】"); continue
        break
    return o
con=sqlite3.connect(DB, timeout=180000)
con.execute("PRAGMA busy_timeout=300000"); con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id,q.options FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.flag='opt_resid' AND f.active=1 AND q.pickable=1""").fetchall()
fix=0; keep=0; drop=0; bak=[]
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
for r in rows:
    try: opts=json.loads(r["options"] or "[]")
    except: opts=[]
    if not isinstance(opts,list) or len(opts)<2: continue
    new=[strip_opt(str(o or "")) for o in opts]
    if any(not x.strip() for x in new):
        drop+=1; continue
    if new==[str(x or "") for x in opts]: continue
    resid=any(TAG.search(x) or CHAP.search(x) for x in new)
    if resid: keep+=1
    else: fix+=1
print("剥尾可清标",fix,"保留留档",keep,"抽空出池",drop)
con.close()
