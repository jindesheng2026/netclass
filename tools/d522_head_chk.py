# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
DB=os.path.join(ROOT,"data","app.db"); EXP=os.path.join(ROOT,"data","export")
PRE=re.compile(u"^\s*[（(]?\s*(?:本小)?题\s*满分\s*\d+\s*分\s*[）)]?\s*[．.。、]?\s*")
IMG=re.compile(r"【IMG:([^】]+)】")
con=sqlite3.connect(r"file:"+DB+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,qtype,stem,answer,analysis,options FROM questions WHERE pickable=1").fetchall()
good=[]
for r in rows:
    s=r["stem"] or ""; m=PRE.match(s)
    if not m: continue
    body=s[m.end():].strip()
    if not body: continue
    t=IMG.sub("",body); t=re.sub(u"[（）()、，,．.：:；;＿_\\-—＝=\s]","",t)
    if len(t)<6: continue
    if PRE.match(body): continue
    if not re.search(u"[一-鿿0-9A-Za-z°=√]",body): continue
    miss=[f for f in IMG.findall(body) if not os.path.exists(os.path.join(ROOT,"data","media",str(r["resource_id"]),f))]
    if miss: continue
    good.append((r,body))
empty_ans=[r for r,b in good if not (r["answer"] or "").strip()]
img_head=[(r,b) for r,b in good if b.startswith("【IMG")]
han_head=[(r,b) for r,b in good if not b.startswith("【IMG")]
print("可剥",len(good)," 缺答案",len(empty_ans)," 正文图起头",len(img_head)," 文本起头",len(han_head))
print("\n--- 图起头抽样 ---")
for r,b in img_head[:10]: print("  #%d A=%s %s"%(r["id"],repr((r["answer"] or "")[:20]),repr(b[:45])))
con.close()
