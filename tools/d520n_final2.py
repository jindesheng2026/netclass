# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
tot=con.execute("SELECT COUNT(*) c FROM questions").fetchone()["c"]
pool=con.execute("SELECT COUNT(*) c FROM questions WHERE pickable=1").fetchone()["c"]
print("总",tot,"在池",pool,"池外",tot-pool)
for f in ("answer_key_vol","relic_stem","stem_answer_shell"):
    inp=con.execute("SELECT COUNT(*) c FROM questions q JOIN quality_flags f ON q.id=f.qid WHERE f.flag=? AND f.active=1 AND q.pickable=1",(f,)).fetchone()["c"]
    totf=con.execute("SELECT COUNT(*) c FROM quality_flags WHERE flag=? AND active=1",(f,)).fetchone()["c"]
    print("  ",f,"active",totf,"在池",inp)
print("\nrelic_stem 池外核验 在池:",con.execute("SELECT COUNT(*) c FROM questions q JOIN quality_flags f ON q.id=f.qid WHERE f.flag='relic_stem' AND f.active=1 AND q.pickable=1").fetchone()["c"])
con.close()
