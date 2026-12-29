# -*- coding: utf-8 -*-
import sqlite3, os, sys, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
tot=con.execute("SELECT COUNT(*) c FROM questions").fetchone()["c"]
inb=con.execute("SELECT COUNT(*) c FROM questions WHERE pickable=1").fetchone()["c"]
print("总:",tot," 在池:",inb," 池外:",tot-inb)
for f in ("answer_tag_trim","issue_r12_dup","ans_anl_mismatch"):
    n=con.execute("SELECT COUNT(*) c FROM quality_flags WHERE flag=? AND active=1",(f,)).fetchone()["c"]
    print("  active",f,n)
# 在池题型分布
for r in con.execute("SELECT qtype,COUNT(*) c FROM questions WHERE pickable=1 GROUP BY qtype ORDER BY c DESC"):
    print("   ",r["qtype"],r["c"])
con.close()
