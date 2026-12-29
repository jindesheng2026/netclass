# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
active_bad={x[0] for x in con.execute("SELECT qid FROM quality_flags WHERE active=1")}
old_sev1={x[0] for x in con.execute("SELECT qid FROM quality_flags WHERE active=0 AND sev=1")}
rows=con.execute("SELECT id,options,answer FROM questions WHERE pickable=1 AND has_answer=0 AND qtype='choice'").fetchall()
IMG=re.compile(u"【IMG:[^】]*】"); STRIP=re.compile(u"[\\s．。；,、/：:（）()【】\\-—_=＋+×÷°%²³√]")
def body(a): return STRIP.sub("",IMG.sub("",a or "")).strip()
good=[];badopt=[]
for r in rows:
    b=body(r["answer"])
    if not re.match(u"^[A-D]$",b): continue
    if r["id"] in active_bad or r["id"] in old_sev1: continue
    try: v=json.loads(r["options"] or "[]")
    except Exception: v=[]
    if not isinstance(v,list) or len(v)!=4: badopt.append((r["id"],"opts_len",v)); continue
    empt=[i for i,o in enumerate(v) if not STRIP.sub("",IMG.sub("",str(o))).strip()]
    if empt: badopt.append((r["id"],"空槽%s"%empt,str(v)[:40]))
    else: good.append(r["id"])
print("可翻",len(good)," 选项有问题",len(badopt))
for x in badopt[:10]: print("  ",x)
# 导出 good 清单
import csv
with open(os.path.join(ROOT,"data","export","d521_choice_ha_restore.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["qid"]); w.writerows([[i] for i in good])
print("清单已导出",len(good))
con.close()
