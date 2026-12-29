# -*- coding: utf-8 -*-
import sqlite3, os, json, re
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for i in [589146,607733]:
    r=con.execute("SELECT options FROM questions WHERE id=?",(i,)).fetchone()
    opts=json.loads(r["options"])
    res=[o for o in opts if re.search(u"课堂练习|\d+\.\d+|实施可持续|根本大法",o)]
    print("#%d 选项数=%d 残文残留=%d"%(i,len(opts),len(res)))
    for o in opts: print("   ",repr(o))
n=con.execute("SELECT COUNT(*) c FROM quality_flags f JOIN questions q ON q.id=f.qid WHERE f.active=1 AND f.flag='opt_resid' AND q.pickable=1").fetchone()["c"]
print("opt_resid 余量",n)
for flag in ["stem_has_ans","qtype_misjudge","tail_relic_clean"]:
    c=con.execute("SELECT COUNT(*) c FROM quality_flags f JOIN questions q ON q.id=f.qid WHERE f.active=1 AND f.flag=? AND q.pickable=1",(flag,)).fetchone()["c"]
    print(flag,c)
con.close()
