# -*- coding: utf-8 -*-
import sqlite3, os, re
ROOT=r"E:\jin\netclass"; MED=os.path.join(ROOT,"data","media")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id,q.qtype,q.stem,q.answer,q.analysis,q.options
FROM quality_flags f JOIN questions q ON q.id=f.qid
WHERE f.flag='watermark_banner' AND f.active=1 AND q.pickable=1""").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】")
IMGDEP=re.compile(u"如图|图中|下图|上图|右图|左图|图\d|见图|下表|上表|图所示|示意图|装置图|平面示意|斜线|阶梯分界线|观察图|根据图")
strip=[]; hold=[]
for r in rows:
    allf=(r["stem"] or "")+(r["answer"] or "")+(r["analysis"] or "")+(r["options"] or "")
    refs=IMG.findall(allf); dep=bool(IMGDEP.search(r["stem"] or ""))
    ans=(r["answer"] or "").strip()
    if refs or dep: hold.append(r); continue
    if ans: strip.append(r)   # 自足且答案在位
    else: hold.append(r)      # 自足但缺答案，留档另案
print("摘标候选(自足+答案在位)",len(strip))
for r in strip:
    print("  #%d rid=%s [%s] A=%s S=%s"%(r["id"],r["resource_id"],r["qtype"],
        (r["answer"] or "")[:12].replace("\n"," "),(r["stem"] or "")[:34].replace("\n"," ")))
print("\n留档",len(hold))
con.close()
