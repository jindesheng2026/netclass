# -*- coding: utf-8 -*-
import sqlite3, os, sys, time
ROOT=r"E:\jin\netclass"
for db in [os.path.join(ROOT,"data","backup","app_20261212_0920.db"),
           os.path.join(ROOT,"data","backup","app_20261210_pre_q7.db")]:
    if not os.path.exists(db): continue
    try:
        c=sqlite3.connect(r"file:"+db+"?mode=ro",uri=True)
        tot=c.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
        inb=c.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]
        print(os.path.basename(db),"总:",tot," 在池:",inb," 池外:",tot-inb)
        c.close()
    except Exception as e:
        print(db,"ERR",e)
