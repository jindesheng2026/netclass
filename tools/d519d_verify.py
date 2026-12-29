# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=list(csv.reader(open(os.path.join(ROOT,"data","export","d519d_answer_tag.csv"),encoding="utf-8-sig")))
data=rows[1:]
random.seed(5)
for qid,rid,qt,old,new in random.sample(data,12):
    qid=int(qid)
    t=con.execute("SELECT answer FROM questions WHERE id=?",(qid,)).fetchone()
    match=(t["answer"]==new)
    b=con.execute("SELECT flag FROM _d518_bak WHERE id=? ORDER BY ts DESC LIMIT 1",(qid,)).fetchone()
    print("#%d 已更新=%s 备份=%s"%(qid,match,b["flag"] if b else "无"))
    print("  旧:",repr(old[:40])); print("  新:",repr(new[:36]))
# 大盘
tot=con.execute("SELECT COUNT(*) c FROM questions").fetchone()["c"]
inb=con.execute("SELECT COUNT(*) c FROM questions WHERE pickable=1").fetchone()["c"]
print("\n大盘 总:",tot," 在池:",inb," 池外:",tot-inb)
con.close()
