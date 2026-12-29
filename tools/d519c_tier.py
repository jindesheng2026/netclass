# -*- coding: utf-8 -*-
# D519-C 卷内矛盾副本分档：答案残片信号 + 解析配套度
import sqlite3, os, sys, re, collections, csv
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
EXP=os.path.join(ROOT,"data","export")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
by=collections.defaultdict(list)
for r in rows:
    k1=(r["stem"] or "").replace(" ","").replace("\n","")
    k2=(r["options"] or "").replace(" ","").replace("\n","")
    if len(k1)<12: continue
    by[(r["resource_id"],k1,k2)].append(r)
dup=[v for v in by.values() if len(v)>=2]

def ans_kind(a):
    na=qa._nz(a or "")
    if not na: return "空"
    if na in qa._ANS_GENERIC: return "占位"
    if not qa._ANSWER_SHELL_LBL.sub("",na).strip(): return "空壳"
    if qa._ANSWER_TAIL_FRAG.search(na) and not re.search(u"[0-9)）。°%]$",na): return "尾残"
    if na.count("(")+na.count("（")!=na.count(")")+na.count("）"): return "括号未闭"
    cm=qa._ANS_COORD_FRAG.match(na)
    if cm and (not cm.group(1) or not cm.group(2)): return "坐标残"
    if qa._ANS_RATIO_FRAG.match(na.strip()): return "比例残"
    if len(na)<=1: return "单字"
    return "正常"

BAD={"空","占位","空壳","尾残","括号未闭","坐标残","比例残","单字"}
out=[]
for v in dup:
    rec=[]
    for x in v:
        k=ans_kind(x["answer"])
        rec.append({"id":x["id"],"rid":x["resource_id"],"seq":x["seq"],"qtype":x["qtype"],
                    "ans":qa._nz(x["answer"])[:22],"kind":k,"al":len(x["analysis"] or ""),
                    "stem":(x["stem"] or "").replace("\n"," ")[:34]})
    kinds=[r["kind"] for r in rec]
    if all(k in BAD for k in kinds): bucket="双坏"
    elif any(k in BAD for k in kinds): bucket="一正一坏"
    else: bucket="双正常(冲突)"
    out.append((bucket,rec))

stat=collections.Counter(b for b,_ in out)
print("分档:",dict(stat))
for bucket in ("一正一坏","双坏","双正常(冲突)"):
    grp=[r for b,r in out if b==bucket]
    print("\n===== %s：%d 组 ====="%(bucket,len(grp)))
    for rec in grp:
        for r in rec:
            print("  #%d seq=%d [%s] 答:[%s] %s 析长=%d 干:%s"%(r["id"],r["seq"],r["qtype"],r["ans"],r["kind"],r["al"],r["stem"]))
        print("  -")
con.close()
