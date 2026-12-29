# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
MED=os.path.join(ROOT,"data","media")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for rid in (27927,27959,15438,13529):
    d=os.path.join(MED,str(rid))
    imgs=sorted(os.listdir(d)) if os.path.isdir(d) else []
    imgs=[x for x in imgs if x.lower().endswith((".png",".jpg",".jpeg",".gif",".webp"))]
    print("\n=== rid=%s 磁盘图 %d 张 ==="%(rid,len(imgs)))
    for x in imgs[:12]: print("  ",x)
    rs=con.execute("SELECT id,seq,stem,options FROM questions WHERE resource_id=? ORDER BY seq",(rid,)).fetchall()
    print("  题数:",len(rs))
    for rr in rs[:8]:
        tag=qa.IMG_RE.findall((rr["stem"] or "")+(rr["options"] or ""))
        print("   seq=%s id=%s 挂图:%s"%(rr["seq"],rr["id"],tag))
con.close()
