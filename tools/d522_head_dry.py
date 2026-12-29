# -*- coding: utf-8 -*-
# D522 题干开头分值前缀（本小题/本题满分X分）剥离分档
import sqlite3, os, sys, re, csv
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
DB=os.path.join(ROOT,"data","app.db"); EXP=os.path.join(ROOT,"data","export")
PRE=re.compile(u"^\s*[（(]?\s*(?:本小)?题\s*满分\s*\d+\s*分\s*[）)]?\s*[．.。、]?\s*")
IMG=re.compile(r"【IMG:([^】]+)】")
JUNK=re.compile(u"[（）()、，,．.：:；;＿_\\-—＝=\s]")
con=sqlite3.connect(r"file:"+DB+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,qtype,stem,answer,analysis,options FROM questions WHERE pickable=1").fetchall()
good=[]; bad=[]
for r in rows:
    s=r["stem"] or ""
    m=PRE.match(s)
    if not m: continue
    body=s[m.end():].strip()
    if not body: bad.append((r,"剥后空")); continue
    # 剥后正文实质内容
    t=IMG.sub("",body); t=JUNK.sub("",t)
    if len(t)<6: bad.append((r,"剥后过短:"+repr(body[:20]))); continue
    # 剥后仍以分值/大题头开头
    if PRE.match(body): bad.append((r,"多层前缀")); continue
    # 空壳指令词
    if not re.search(u"[一-鿿0-9A-Za-z°=√]",body): bad.append((r,"无正文主体")); continue
    # IMG 落地核验
    miss=[f for f in IMG.findall(body) if not os.path.exists(os.path.join(ROOT,"data","media",str(r["resource_id"]),f))]
    if miss: bad.append((r,"图缺")); continue
    good.append((r,body))
print("前缀命中",len(good)+len(bad)," 可剥",len(good)," 留档",len(bad))
print("\n--- 可剥抽样 ---")
for r,b in good[:20]: print("  #%d [%s] %s"%(r["id"],r["qtype"],repr(b[:50])))
print("\n--- 留档抽样 ---")
for r,why in bad[:15]: print("  #%d %s S=%s"%(r["id"],why,repr((r["stem"] or "")[:40])))
os.makedirs(EXP,exist_ok=True)
with open(os.path.join(EXP,"d522_head_good.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["qid","rid","qtype","stem_old","stem_new"])
    for r,b in good: w.writerow([r["id"],r["resource_id"],r["qtype"],r["stem"],b])
con.close()
