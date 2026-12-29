# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
exec(open(os.path.join(ROOT,"tools","d521_roll_apply.py")).read().split("con=sqlite3")[0])
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True); con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id,q.qtype,q.stem,q.answer FROM quality_flags f
JOIN questions q ON q.id=f.qid WHERE f.active=1 AND f.flag='answer_relic_roll'""").fetchall()
buck=collections.Counter(); short=[]; long=[]
for r in rows:
    b=clean(r["answer"] or "")
    t=IMG.sub("",b); t=re.sub(r"\s","",t)
    if len(t)<2: continue
    if TAG.search(b) or PAPER.search(b) or PAGE.search(b): continue
    if body_bad(b): continue
    han=len(re.findall(u"[一-龥]",b))
    imgn=len(IMG.findall(b))
    # 与题干前缀相似
    sa=IMG.sub("",b); ss=IMG.sub("",r["stem"] or "")
    sa=re.sub(r"\s","",sa); ss=re.sub(r"\s","",ss)
    pref=0
    for k in range(min(12,len(sa),len(ss))):
        if sa[k]==ss[k]: pref+=1
    sim=pref/max(1,min(12,len(sa)))
    if han<=10 and sim<0.5 and not re.search(u"【解析】|【查阅|解：|答：",b):
        short.append((r,b,han,sim))
    else:
        long.append((r,b,han,sim,round(sim,2)))
print("短答案候选",len(short)," 长文本/相似串题",len(long))
print("\n--- 短答案 ---")
for r,b,h,s in short: print("  #%d han=%d sim=%.2f %s"%(r["id"],h,s,repr(b[:40])))
print("\n--- 长文本/相似 抽样 ---")
for r,b,h,s,sm in long[:20]: print("  #%d han=%d sim=%.2f %s"%(r["id"],h,sm,repr(b[:44])))
con.close()
