# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
ids=(524302,524305,524371,543313,545274,545277,1267093,1267121,1267336,1267446,1267645,1268274,2250602)
for qid in ids:
    fl=con.execute("SELECT flag,sev,active FROM quality_flags WHERE qid=?",(qid,)).fetchall()
    r=con.execute("SELECT pickable,resource_id FROM questions WHERE id=?",(qid,)).fetchone()
    print("#%d rid=%s pick=%d flags=%s"%(qid,r["resource_id"],r["pickable"],[(x["flag"],x["sev"],x["active"]) for x in fl]))
print("\n既有 img_head_unfixed active:")
for x in con.execute("SELECT qid,rid FROM quality_flags WHERE flag='img_head_unfixed' AND active=1"):
    print("  ",x["qid"],x["rid"])
con.close()
