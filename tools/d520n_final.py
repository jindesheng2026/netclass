# -*- coding: utf-8 -*-
import sqlite3, os, collections
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
tot=con.execute("SELECT COUNT(*) c FROM questions").fetchone()["c"]
pool=con.execute("SELECT COUNT(*) c FROM questions WHERE pickable=1").fetchone()["c"]
out=tot-pool
print("总",tot,"在池",pool,"池外",out)
print("\ncond_reason 在池剩余:")
for r in con.execute("SELECT cond_reason,COUNT(*) c FROM questions WHERE pickable=1 AND coalesce(trim(cond_reason),'')<>'' GROUP BY cond_reason ORDER BY c DESC"):
    print("  ",r["c"],r["cond_reason"])
print("\n本轮新flag active:")
for r in con.execute("SELECT flag,sev,COUNT(*) c FROM quality_flags WHERE active=1 AND flag IN ('answer_key_vol','stem_answer_shell') GROUP BY flag,sev"):
    print("  ",r["flag"],"sev",r["sev"],r["c"])
print("\nanswer_key_vol 池外核验:")
print("  在池",con.execute("SELECT COUNT(*) c FROM questions q JOIN quality_flags f ON q.id=f.qid WHERE f.flag='answer_key_vol' AND f.active=1 AND q.pickable=1").fetchone()["c"])
con.close()
