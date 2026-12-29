# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap=qa._subject_map(con)
for i in [1278822,2174074,2182565,2208889,2235550]:
    r=con.execute("SELECT * FROM questions WHERE id=?",(i,)).fetchone()
    d=dict(r); d["_subject"]=smap.get(r["resource_id"],"")
    fs=qa.check_q(d)
    print("#%d [%s]"%(i,r["qtype"]))
    for f in fs: print("   ",f[0],f[1],f[2])
    print("   尾:",repr((r["stem"] or "")[-30:]))
con.close()
