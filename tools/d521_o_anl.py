# -*- coding: utf-8 -*-
import sqlite3, os, re
ROOT=r"E:\jin\netclass"; MED=os.path.join(ROOT,"data","media")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
ids=[524302,524305,524371,543313,545274,545277,1267093,1267121,1267336,1267446,1267645,1268274,2250602]
HEAD=re.compile(u"【IMG:([^】\s]+)(?!】)")
for i in ids:
    r=con.execute("SELECT id,resource_id,analysis,stem FROM questions WHERE id=?",(i,)).fetchone()
    a=r["analysis"] or ""
    heads=HEAD.findall(a)
    extant=[fn for fn in heads if os.path.exists(os.path.join(MED,str(r["resource_id"]),fn))]
    miss=[fn for fn in heads if not os.path.exists(os.path.join(MED,str(r["resource_id"]),fn))]
    fs=con.execute("SELECT flag,sev,active FROM quality_flags WHERE qid=?",(i,)).fetchall()
    print("#%d rid=%s 断头%d 在位%d 缺%d 标=%s"%(i,r["resource_id"],len(heads),len(extant),len(miss),[(x["flag"],x["active"]) for x in fs]))
    for fn in heads: print("     ",fn,"OK" if os.path.exists(os.path.join(MED,str(r["resource_id"]),fn)) else "缺")
con.close()
