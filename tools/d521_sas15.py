# -*- coding: utf-8 -*-
import sqlite3, os, re
ROOT=r"E:\jin\netclass"; MED=os.path.join(ROOT,"data","media")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
ids=[9993,178988,206214,206215,206216,223789,223791,223793,223939,224598,224961,1333906,1488599,1489486,1489859]
IMG=re.compile(u"【IMG:([^】]*)】")
def files(rid):
    d=os.path.join(MED,str(rid)); return set(os.listdir(d)) if os.path.isdir(d) else set()
for i in ids:
    r=con.execute("SELECT q.resource_id rid,q.stem,q.answer,q.options,q.analysis FROM questions q WHERE q.id=?",(i,)).fetchone()
    if not r: print("#%d 已删"%i); continue
    refs=IMG.findall(r["stem"] or ""); fs=files(r["rid"])
    miss=[x for x in refs if x not in fs]
    a=(r["answer"] or "").strip(); n=(r["analysis"] or "").strip(); o=r["options"] or "[]"
    print("#%d rid=%s refs=%d 缺图=%d 答案空=%d 解析空=%d 选项=%s"%(i,r["rid"],len(refs),len(miss),not a,not n,o[:12]))
    print("    S=%s"%(r["stem"] or "").replace("\n"," ")[:70])
con.close()
