# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for qid in (1062232,1064975,2096694):
    r=con.execute("SELECT id,rid,stem,analysis FROM questions q WHERE id=?",(qid,)).fetchone() if False else con.execute("SELECT id,resource_id,stem,analysis FROM questions WHERE id=?",(qid,)).fetchone()
    al=r["analysis"] or ""
    ms=list(qa._ANL_SRC.finditer(al))
    print("\n#%d rid=%s 解析长:%d 题源标记:%d"%(r["id"],r["resource_id"],len(al),len(ms)))
    for m in ms:
        print("  @%d: …%s…"%(m.start(),al[m.start()-10:m.start()+40].replace("\n"," ")))
con.close()
