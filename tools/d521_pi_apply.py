# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json, csv, datetime
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
DB=os.path.join(ROOT,"data","app.db"); ap=sys.argv[1] if len(sys.argv)>1 else "--dry"
con=sqlite3.connect(DB,timeout=180000); con.row_factory=sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")
active_bad={x[0] for x in con.execute("SELECT qid FROM quality_flags WHERE active=1")}
old_sev1={x[0] for x in con.execute("SELECT qid FROM quality_flags WHERE active=0 AND sev=1")}
rows=con.execute("SELECT id,resource_id,options,answer,stem FROM questions WHERE pickable=1 AND has_answer=0 AND qtype='choice'").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】"); STRIP=re.compile(u"[\\s．。；,、/：:（）()【】\\-—_=＋+×÷°%²³√]")
def body(a): return STRIP.sub("",IMG.sub("",a or "")).strip()
def fns(a): return IMG.findall(a or "")
def m_ok(rid,fn): return os.path.exists(os.path.join(ROOT,"data","media",str(rid),fn))
good=[];skip=[]
for r in rows:
    b=body(r["answer"])
    if not re.match(u"^[A-D]$",b): continue
    if r["id"] in active_bad or r["id"] in old_sev1: continue
    try: v=json.loads(r["options"] or "[]")
    except Exception: v=[]
    if not isinstance(v,list) or len(v)!=4: skip.append((r["id"],"opts")); continue
    allf=[]
    for o in v: allf+=fns(o)
    allf+=fns(r["stem"])
    if not allf: skip.append((r["id"],"无IMG")); continue
    bad=[f for f in allf if not m_ok(r["resource_id"],f)]
    if bad: skip.append((r["id"],"缺图%s"%bad[:2])); continue
    good.append(r["id"])
print("纯图选项可翻",len(good),"跳过",len(skip))
for x in skip[:10]: print("  跳过",x)
if ap=="--apply":
    tn=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for i in good:
        r=con.execute("SELECT id,resource_id,stem,answer,analysis FROM questions WHERE id=?",(i,)).fetchone()
        con.execute("INSERT INTO _d518_bak(id,rid,stem,answer,analysis,flag,ts) VALUES(?,?,?,?,?,?,?)",
                    (r["id"],r["resource_id"],r["stem"],r["answer"],r["analysis"],"d521_ha_restore_pi",tn))
        con.execute("UPDATE questions SET has_answer=1 WHERE id=?",(i,))
    con.commit(); print("已翻 ha=1:",len(good))
else:
    with open(os.path.join(ROOT,"data","export","d521_choice_pi_restore.csv"),"w",newline="",encoding="utf-8-sig") as f:
        w=csv.writer(f); w.writerow(["qid"]); w.writerows([[i] for i in good])
con.close()
