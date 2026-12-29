# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
RID=737157
# 同卷全部题
qs=con.execute("SELECT id,seq,qtype,pickable,stem,answer,analysis FROM questions WHERE resource_id=? ORDER BY seq,id",(RID,)).fetchall()
print("rid=%s 题目数=%d  在池=%d"%(RID,len(qs),sum(1 for x in qs if x["pickable"]==1)))
for q in qs:
    st=(q["stem"] or "").replace("\n"," ")[:38]
    an=(q["answer"] or "")[:14]
    al=len(q["analysis"] or "")
    print("  #%d seq=%d 池=%d [%s] 答:[%s] 析长=%d 干:%s"%(q["id"],q["seq"],q["pickable"],q["qtype"],an,al,st))
# 正本 2194489
for tid in (2194489,2194488,2194486,2194483,2194126,2194121):
    t=con.execute("SELECT id,resource_id,pickable,qtype,stem,answer,analysis FROM questions WHERE id=?",(tid,)).fetchone()
    if t:
        print("\n正本#%d rid=%s 池=%d [%s] 答:[%s] 干:%s"%(t["id"],t["resource_id"],t["pickable"],t["qtype"],(t["answer"] or "")[:14],(t["stem"] or "").replace("\n"," ")[:40]))
con.close()
