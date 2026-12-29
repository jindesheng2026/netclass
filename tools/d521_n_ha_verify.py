# -*- coding: utf-8 -*-
import sqlite3, os, csv, random
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
ids=[int(r["qid"]) for r in csv.DictReader(open(os.path.join(ROOT,"data","export","d521_n_ha_flip.csv"),encoding="utf-8-sig"))]
random.seed(3); bad=0
for i in random.sample(ids,25):
    r=con.execute("SELECT has_answer FROM questions WHERE id=?",(i,)).fetchone()
    f=con.execute("SELECT active FROM quality_flags WHERE qid=? AND flag='ha_hold_review'",(i,)).fetchone()
    if r["has_answer"]!=1 or (f and f["active"]==1): bad+=1; print("  异常 #%d"%i)
print("抽样",25," 异常",bad)
n=con.execute("SELECT COUNT(*) c FROM quality_flags f JOIN questions q ON q.id=f.qid WHERE f.active=1 AND f.flag='ha_hold_review' AND q.pickable=1").fetchone()["c"]
h=con.execute("SELECT COUNT(*) c FROM questions WHERE pickable=1 AND has_answer=1").fetchone()["c"]
t=con.execute("SELECT COUNT(*) c FROM questions WHERE pickable=1").fetchone()["c"]
print("ha_hold_review 余量",n," 在池",t," ha=1",h)
con.close()
