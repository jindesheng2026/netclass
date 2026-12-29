# -*- coding: utf-8 -*-
import sqlite3, os, json, random
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
print("opt_resid active 在池:",con.execute("SELECT COUNT(*) c FROM questions q JOIN quality_flags f ON q.id=f.qid WHERE f.flag='opt_resid' AND f.active=1 AND q.pickable=1").fetchone()["c"])
print("opt_bad 在池:",con.execute("SELECT COUNT(*) c FROM questions q JOIN quality_flags f ON q.id=f.qid WHERE f.flag='opt_bad' AND f.active=1 AND q.pickable=1").fetchone()["c"])
tot=con.execute("SELECT COUNT(*) c FROM questions").fetchone()["c"]
pool=con.execute("SELECT COUNT(*) c FROM questions WHERE pickable=1").fetchone()["c"]
print("总",tot,"在池",pool,"池外",tot-pool)
# 抽样修复后选项
rows=list(csv.DictReader(open(os.path.join(ROOT,"data","export","d520o_opt_strip.csv"),encoding="utf-8-sig"))) if os.path.exists(os.path.join(ROOT,"data","export","d520o_opt_strip.csv")) else []
import csv
rows=list(csv.DictReader(open(os.path.join(ROOT,"data","export","d520o_opt_strip.csv"),encoding="utf-8-sig")))
random.seed(221)
for r in random.sample(rows,8):
    q=con.execute("SELECT options FROM questions WHERE id=?",(r["qid"],)).fetchone()
    print("  #%s 现选项:%s"%(r["qid"],(q["options"] or "")[:70]))
con.close()
