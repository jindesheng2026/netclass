# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
NOPIC=[738558,1563824,2232828,319522,599208,600514,605429,615261,616277]
IMG=re.compile(u"【IMG:([^】]*)】"); HAN=re.compile(u"[一-龥]")
for i in NOPIC:
    r=con.execute("SELECT id,resource_id,qtype,stem,answer,analysis FROM questions WHERE id=?",(i,)).fetchone()
    rid=r["resource_id"]; d=os.path.join(ROOT,"data","media",str(rid))
    exists=os.path.isdir(d); files=os.listdir(d) if exists else []
    vol=con.execute("SELECT id,qtype,stem,answer FROM questions WHERE resource_id=? ORDER BY seq",(rid,)).fetchall()
    intact=sum(1 for q in vol if HAN.search(q["stem"] or ""))
    print("=== #%d rid=%s [%s] 目录存在=%s 文件=%d 卷内%d题 有汉字题干%d ans=%s"%(i,rid,r["qtype"],exists,len(files),len(vol),intact,"有" if (r["answer"] or "").strip() else "空"))
    for q in vol[:6]:
        print("    #%d [%s] %s"%(q["id"],q["qtype"],(q["stem"] or "").replace("\n"," ")[:30]))
con.close()
