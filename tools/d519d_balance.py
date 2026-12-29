# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
print("总:",con.execute("SELECT COUNT(*) c FROM questions").fetchone()["c"])
print("在池:",con.execute("SELECT COUNT(*) c FROM questions WHERE pickable=1").fetchone()["c"])
print("池外:",con.execute("SELECT COUNT(*) c FROM questions WHERE pickable=0").fetchone()["c"])
# 备份表计数
try:
    print("备份表行数:",con.execute("SELECT COUNT(*) c FROM _d518_bak").fetchone()["c"])
    for r in con.execute("SELECT flag,COUNT(*) c FROM _d518_bak GROUP BY flag"):
        print("  备份",r["flag"],r["c"])
except Exception as e: print("备份:",e)
# answer_tag_trim flag 计数
for r in con.execute("SELECT flag,active,COUNT(*) c FROM quality_flags GROUP BY flag,active ORDER BY flag"):
    if r["flag"] in ("answer_tag_trim","issue_r12_dup","ans_anl_mismatch"):
        print("flag",r["flag"],"active",r["active"],r["c"])
con.close()
