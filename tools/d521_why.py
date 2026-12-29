# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
IDS=[174478,174520,284819,337084,453915,606003,1563824,2232828,200736,223126,319522,337441,599208,600514,605271,605429,615261,616277,1546579]
for i in IDS:
    r=con.execute("SELECT id,resource_id,qtype,stem,answer,analysis FROM questions WHERE id=?",(i,)).fetchone()
    d=dict(r); d["_subject"]=""
    res=qa.check_q(d)
    flat=qa._flat(r["stem"])
    print(" #%d [%s] flat=%s 命中=%s"%(r["id"],r["qtype"],repr(flat[:18]),[x[0] for x in res]))
con.close()
