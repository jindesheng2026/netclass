# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
reps=["1838921","1869238","1870918","1876991","1879909","1889915","1904612",
      "1918705","1922057","1927018","2084072","2094612","2148378","2203144","2257474"]
for i in reps:
    r=cur.execute("""SELECT q.id,q.resource_id,q.seq,r.path,r.name FROM questions q
        LEFT JOIN resources r ON r.id=q.resource_id WHERE q.id=?""",(i,)).fetchone()
    print(f"#{r['id']} rid={r['resource_id']} seq={r['seq']}")
    print("  ",r["path"])
con.close()
