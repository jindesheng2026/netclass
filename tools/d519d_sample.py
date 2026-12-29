# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, random, re
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=list(csv.reader(open(os.path.join(ROOT,"data","export","d519d_answer_tag.csv"),encoding="utf-8-sig")))
data=rows[1:]
random.seed(41)
TAG=re.compile(r"【\s*(?:知识点|难度|解析|答案|考点|方法|题型|详解|思路|点拨)\s*】")
for qid,rid,qt,old,new in random.sample(data,14):
    qid=int(qid)
    q=con.execute("SELECT answer,analysis,qtype FROM questions WHERE id=?",(qid,)).fetchone()
    tag=bool(TAG.search(q["answer"] or ""))
    print("\n#%d [%s] 析=%d 残留标签=%s"%(qid,qt,len(q["analysis"] or ""),tag))
    print("  现答:",repr((q["answer"] or "")[:48]))
con.close()
