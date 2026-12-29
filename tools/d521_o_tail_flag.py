# -*- coding: utf-8 -*-
import sqlite3, os, datetime
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB,timeout=180000); con.row_factory=sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")
ids=[2174074,2182565,2208889,2235550]
for i in ids:
    r=con.execute("SELECT id,resource_id FROM questions WHERE id=?",(i,)).fetchone()
    con.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)
    VALUES(?,?,?,?,?,?,?,1) ON CONFLICT(qid,flag) DO UPDATE SET sev=2,detail=excluded.detail,active=1""",
    (r["id"],r["resource_id"],"stem_tail_open",2,"题干「方法/过程如下：」后步骤或待解小问材料缺失，文本层不可重建，留档","qa","d521-o"))
con.commit()
for i in ids:
    print(i, con.execute("SELECT flag,sev,active FROM quality_flags WHERE qid=?",(i,)).fetchall())
con.close()
