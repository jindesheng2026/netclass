# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, datetime, re, json
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
DB=os.path.join(ROOT,"data","app.db")
ap=sys.argv[1] if len(sys.argv)>1 else "--dry"
con=sqlite3.connect(DB,timeout=180000); con.row_factory=sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")
_rows=list(csv.reader(open(os.path.join(ROOT,"data","export","d521_choice_ha_restore.csv"),encoding="utf-8-sig")))
ids=[int(r[0]) for r in _rows[1:]]
print("候选",len(ids))
# 终核：仍在池、ha=0、choice、答案 A-D、4 文本选项非空
IMG=re.compile(u"【IMG:[^】]*】"); STRIP=re.compile(u"[\\s．。；,、/：:（）()【】\\-—_=＋+×÷°%²³√]")
def body(a): return STRIP.sub("",IMG.sub("",a or "")).strip()
good=[];skip=0
for i in ids:
    r=con.execute("SELECT id,qtype,answer,options,has_answer,pickable FROM questions WHERE id=?",(i,)).fetchone()
    if not r or r["pickable"]!=1 or r["has_answer"]!=0 or r["qtype"]!="choice": skip+=1; continue
    b=body(r["answer"])
    if not re.match(u"^[A-D]$",b): skip+=1; continue
    try: v=json.loads(r["options"] or "[]")
    except Exception: v=[]
    if not isinstance(v,list) or len(v)!=4: skip+=1; continue
    if any(not body(o) for o in v): skip+=1; continue
    good.append(i)
print("终核可翻",len(good),"跳过",skip)
if ap=="--apply":
    tn=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for i in good:
        r=con.execute("SELECT id,resource_id,stem,answer,analysis FROM questions WHERE id=?",(i,)).fetchone()
        con.execute("INSERT INTO _d518_bak(id,rid,stem,answer,analysis,flag,ts) VALUES(?,?,?,?,?,?,?)",
                    (r["id"],r["resource_id"],r["stem"],r["answer"],r["analysis"],"d521_ha_restore",tn))
        con.execute("UPDATE questions SET has_answer=1 WHERE id=?",(i,))
    con.commit()
    print("已翻 ha=1:",len(good))
con.close()
