# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
IDS=[174478,174520,284819,291544,337084,453915,606003,738558,1563824,2232828,200736,223126,291011,291545,291546,291547,291548,319522,337441,599208,600514,605271,605429,615261,616277,1546579]
IMG=re.compile(u"【IMG:([^】]*)】")
for i in IDS:
    r=con.execute("SELECT id,resource_id,stem,answer,analysis FROM questions WHERE id=?",(i,)).fetchone()
    rid=r["resource_id"]
    d=os.path.join(ROOT,"data","media",str(rid))
    files=os.listdir(d) if os.path.isdir(d) else []
    used=set()
    for f in ("stem","answer","analysis"):
        used|={x for x in IMG.findall(r[f] or "")}
    # 同卷其他题引用的图
    vol=con.execute("SELECT stem,answer,analysis,options FROM questions WHERE resource_id=?",(rid,)).fetchall()
    vused=set()
    for q in vol:
        for f in ("stem","answer","analysis","options"):
            vused|={x for x in IMG.findall(q[f] or "")}
    unused=[f for f in files if f not in vused]
    print(" #%d rid=%s 文件%d 全卷引用%d 未引%d | ans=%s"%(i,rid,len(files),len(vused),len(unused),"有" if (r["answer"] or "").strip() else "空"))
con.close()
