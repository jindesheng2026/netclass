# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
# 核验 opt5
TAG=re.compile(r"题型\s*[一二三四五六七八九十0-9]+|课堂练习|\d{2,3}．已知")
for i in [2123933,2123934,2126443,2123937,2171544]:
    r=con.execute("SELECT options FROM questions WHERE id=?",(i,)).fetchone()
    opts=json.loads(r["options"]); res=[o for o in opts if TAG.search(o)]
    print("#%d 残文残留=%d"%(i,len(res)))
# 小族实时命中
smap=qa._subject_map(con)
rows=con.execute("SELECT id,resource_id,seq,stem,qtype,answer,analysis,options FROM questions WHERE pickable=1").fetchall()
for target in ["stem_tail_open","missing_script"]:
    print("\n=== %s ==="%target)
    for r in rows:
        d=dict(r); d["_subject"]=smap.get(r["resource_id"],"")
        if any(x[0]==target for x in qa.check_q(d)):
            print("  #%d [%s] S=%s"%(r["id"],r["qtype"],(r["stem"] or "")[:60].replace("\n"," ")))
con.close()
