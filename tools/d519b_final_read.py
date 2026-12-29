# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=list(csv.reader(open(os.path.join(ROOT,"data","export","d519b_drop_final.csv"),encoding="utf-8-sig")))
hdr=rows[0]; data=[(int(a),int(b),int(c)) for a,b,c in rows[1:]]
random.seed(5)
for qid,rid,keep in random.sample(data,15):
    q=con.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    k=con.execute("SELECT * FROM questions WHERE id=?",(keep,)).fetchone()
    same = qa._flat(q["stem"])==qa._flat(k["stem"]) and qa._flat(q["options"])==qa._flat(k["options"])
    print("#%d(rid=%s) 主条#%d 同题=%s 答:[%s]/[%s]"%(qid,rid,keep,same,qa._nz(q["answer"])[:10],qa._nz(k["answer"])[:10]))
    if not same: print("  !! 干:",qa._flat(q["stem"])[:30],"|",qa._flat(k["stem"])[:30])
con.close()
