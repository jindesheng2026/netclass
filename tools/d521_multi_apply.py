# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json, datetime
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
DB=os.path.join(ROOT,"data","app.db"); ap=sys.argv[1] if len(sys.argv)>1 else "--dry"
con=sqlite3.connect(DB,timeout=180000); con.row_factory=sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")
IDS=[179206,179238,179786,832195,832214]
IMG=re.compile(u"【IMG:([^】]*)】"); STRIP=re.compile(u"[\\s．。；,、/：:（）()【】\\-—_=＋+×÷°%²³√]")
def body(a): return STRIP.sub("",IMG.sub("",a or "")).strip()
good=[];skip=[]
for i in IDS:
    r=con.execute("SELECT id,resource_id,options,answer,stem,has_answer FROM questions WHERE id=?",(i,)).fetchone()
    if not r or r["has_answer"]!=0: skip.append((i,"状态")); continue
    ans=re.sub(u"[^A-D]","",r["answer"] or "")
    if not re.match(u"^[A-D]{2,4}$",ans): skip.append((i,"答案")); continue
    try: v=json.loads(r["options"] or "[]")
    except Exception: v=[]
    if not isinstance(v,list) or len(v)!=4: skip.append((i,"选项数")); continue
    fns=[f for o in v for f in IMG.findall(o)]+IMG.findall(r["stem"] or "")
    bad=[f for f in fns if not os.path.exists(os.path.join(ROOT,"data","media",str(r["resource_id"]),f))]
    if bad: skip.append((i,"缺图")); continue
    if any(not body(o) and not IMG.search(str(o)) for o in v): skip.append((i,"空槽")); continue
    good.append(i)
print("多选可翻",len(good),"跳过",skip)
if ap=="--apply":
    tn=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for i in good:
        r=con.execute("SELECT id,resource_id,stem,answer,analysis FROM questions WHERE id=?",(i,)).fetchone()
        con.execute("INSERT INTO _d518_bak(id,rid,stem,answer,analysis,flag,ts) VALUES(?,?,?,?,?,?,?)",
                    (r["id"],r["resource_id"],r["stem"],r["answer"],r["analysis"],"d521_ha_restore_multi",tn))
        con.execute("UPDATE questions SET has_answer=1 WHERE id=?",(i,))
    con.commit(); print("已翻",len(good))
con.close()
