# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
tot=con.execute("SELECT COUNT(*) n FROM questions").fetchone()["n"]
pool=con.execute("SELECT COUNT(*) n FROM questions WHERE pickable=1").fetchone()["n"]
ha1=con.execute("SELECT COUNT(*) n FROM questions WHERE pickable=1 AND has_answer=1").fetchone()["n"]
ha0=con.execute("SELECT COUNT(*) n FROM questions WHERE pickable=1 AND has_answer=0").fetchone()["n"]
print("总",tot,"在池",pool,"ha=1",ha1,"ha=0",ha0)
for f in ["ha_hold_review","qtype_misjudge"]:
    n=con.execute("SELECT COUNT(*) n FROM quality_flags WHERE flag=? AND active=1",(f,)).fetchone()["n"]
    print(f,"active",n)
# sev1 在池核查
s1=con.execute("SELECT COUNT(*) n FROM quality_flags f JOIN questions q ON q.id=f.qid WHERE f.active=1 AND f.sev=1 AND q.pickable=1").fetchone()["n"]
print("sev1 在池漏网",s1)
con.close()
