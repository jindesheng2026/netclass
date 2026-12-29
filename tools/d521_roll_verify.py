# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, re
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
ids=[r["qid"] for r in csv.DictReader(open(os.path.join(ROOT,"data","export","d521_roll_good.csv"),encoding="utf-8-sig"))]
TAG=re.compile(u"【\s*(?:知识点|难度|解析|答案|考点|方法|题型|详解|思路|点拨)\s*】")
bad=0
for i in ids:
    r=con.execute("SELECT answer FROM questions WHERE id=?",(i,)).fetchone()
    f=con.execute("SELECT sev FROM quality_flags WHERE qid=? AND flag='answer_tag_trim' AND active=1",(i,)).fetchone()
    if TAG.search(r["answer"] or "") or not f or f["sev"]!=0: bad+=1; print("  异常 #%d"%i)
print("核验",len(ids)," 异常",bad)
# 留档余量
n=con.execute("SELECT COUNT(*) c FROM quality_flags f JOIN questions q ON q.id=f.qid WHERE f.active=1 AND f.flag='answer_relic_roll' AND q.pickable=1").fetchone()["c"]
print("answer_relic_roll 在池留档",n)
con.close()
