# -*- coding: utf-8 -*-
# D522 题干开头分值前缀剥离：文本起头正文完好可剥；图起头/过短留档
import sqlite3, os, sys, re, datetime, csv
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
DB=os.path.join(ROOT,"data","app.db"); EXP=os.path.join(ROOT,"data","export")
ap=sys.argv[1] if len(sys.argv)>1 else "--dry"
PRE=re.compile(u"^\s*[（(]?\s*(?:本小)?题\s*满分\s*\d+\s*分\s*[）)]?\s*[．.。、]?\s*")
IMG=re.compile(r"【IMG:([^】]+)】")
con=sqlite3.connect(DB,timeout=180000) if ap=="--apply" else sqlite3.connect(r"file:"+DB+"?mode=ro",uri=True)
if ap=="--apply":
    con.execute("PRAGMA busy_timeout=300000")
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,qtype,stem,answer FROM questions WHERE pickable=1").fetchall()
good=[]; keep=[]
for r in rows:
    s=r["stem"] or ""; m=PRE.match(s)
    if not m: continue
    body=s[m.end():].strip()
    if not body: keep.append((r,"空")); continue
    t=IMG.sub("",body); t=re.sub(u"[（）()、，,．.：:；;＿_\\-—＝=\s]","",t)
    if len(t)<6: keep.append((r,"过短")); continue
    if body.startswith("【IMG"): keep.append((r,"图起头")); continue
    if PRE.match(body): keep.append((r,"多层")); continue
    if not re.search(u"[一-鿿0-9A-Za-z°=√]",body): keep.append((r,"无主体")); continue
    miss=[f for f in IMG.findall(body) if not os.path.exists(os.path.join(ROOT,"data","media",str(r["resource_id"]),f))]
    if miss: keep.append((r,"图缺")); continue
    good.append((r,body))
print("可剥",len(good)," 留档",len(keep))
from collections import Counter
print(Counter(w for _,w in keep))
if ap=="--apply":
    tn=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for r,body in good:
        con.execute("INSERT INTO _d518_bak(id,rid,stem,answer,analysis,flag,ts) VALUES(?,?,?,?,?,?,?)",
                    (r["id"],r["resource_id"],r["stem"],r["answer"],None,"stem_head_trim",tn))
        con.execute("UPDATE questions SET stem=? WHERE id=?",(body,r["id"]))
        con.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)
        VALUES(?,?,?,?,?,?,?,1) ON CONFLICT(qid,flag) DO UPDATE SET sev=0,detail=excluded.detail,active=1""",
        (r["id"],r["resource_id"],"stem_head_trim",0,"题干开头分值前缀（本小题/本题满分X分）截断，正文保留","qa","d522"))
    con.commit()
    print("已剥前缀写库",len(good))
else:
    os.makedirs(EXP,exist_ok=True)
    with open(os.path.join(EXP,"d522_head_good.csv"),"w",newline="",encoding="utf-8-sig") as f:
        w=csv.writer(f); w.writerow(["qid","rid","qtype","stem_old","stem_new"])
        for r,b in good: w.writerow([r["id"],r["resource_id"],r["qtype"],r["stem"],b])
con.close()
