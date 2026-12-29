# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
q=con.execute("SELECT * FROM questions WHERE id=2194487").fetchone()
if q:
    print("pickable=",q["pickable"]," rid=",q["resource_id"]," seq=",q["seq"]," type=",q["qtype"])
    print("题干:",(q["stem"] or "").replace("\n"," ")[:120])
    print("答案:",repr((q["answer"] or "")[:120]))
    print("解析:",(q["analysis"] or "").replace("\n"," ")[:160])
    print("选项:",(q["options"] or "")[:120])
else:
    print("库中无此 id")
# 备份表
try:
    b=con.execute("SELECT * FROM _d518_bak WHERE id=2194487").fetchone()
    if b: print("\n备份:",dict(b))
except Exception as e: print("备份表:",e)
# flag
for f in con.execute("SELECT * FROM quality_flags WHERE qid=2194487"):
    print("flag:",dict(f))
# 大盘
tot=con.execute("SELECT COUNT(*) c FROM questions").fetchone()["c"]
inb=con.execute("SELECT COUNT(*) c FROM questions WHERE pickable=1").fetchone()["c"]
print("\n大盘 总:",tot," 在池:",inb," 池外:",tot-inb)
con.close()
