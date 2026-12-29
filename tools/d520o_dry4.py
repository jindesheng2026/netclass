# -*- coding: utf-8 -*-
import sqlite3, os, json, re
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
TAG=re.compile(r"题型\s*[0-9一二三四五六七八九]|巩固训练|题组\s*[0-9一二三四五六七八九]|能力提升|拓展提升|基础过关|课堂练习|专项训练|随堂练习|课后作业|变式训练|拓展延伸|例题|👉|页\s*\d+|第\s*\d+\s*题|考点\s*\d")
CHAP=re.compile(r"\s\d+(?:[.．·]\d+)+\s*《?[一-龥][^【】《》]*》?\s*$")
# 章节号：前导空白 + 数字.数字 + 连续中文标题（夹 IMG 也认）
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
    if TAG.search(x) or CHAP.search(x): return True
    if CHAP_LOOSE.search(x): return True
    return False
rows=con.execute("""SELECT q.id,q.options FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.flag='opt_resid' AND f.active=1 AND q.pickable=1""").fetchall()
fix=keep=drop=0; keep_list=[]
for r in rows:
    try: opts=json.loads(r["options"] or "[]")
    except: opts=[]
    if not isinstance(opts,list) or len(opts)<2: continue
    new=[strip_opt(str(o or "")) for o in opts]
    if any(not x.strip() for x in new): drop+=1; continue
    if new==[str(x or "") for x in opts]: continue
    if any(residual(x) for x in new): keep+=1; keep_list.append((r["id"],new))
    else: fix+=1
print("剥净清标",fix,"保留留档",keep,"抽空出池",drop)
for qid,new in keep_list:
    print("  #%d"%qid,[b[:30] for b in new])
con.close()
