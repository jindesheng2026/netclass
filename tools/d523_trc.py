# -*- coding: utf-8 -*-
import sqlite3, os, re
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id,q.qtype,q.stem,q.answer,q.analysis
FROM quality_flags f JOIN questions q ON q.id=f.qid
WHERE f.flag='tail_relic_clean' AND f.active=1 AND q.pickable=1 ORDER BY q.id""").fetchall()
def nz(s): return re.sub(u"\s","",s or "")
for r in rows:
    sa=nz(r["stem"]); aa=nz(r["answer"])
    # 答案与题干相似度
    sim=len(set(aa)&set(sa))/max(1,len(aa))
    print("#%d [%s] 干=%d 答=%d"%(r["id"],r["qtype"],len(sa),len(aa)))
    print("   A:",repr((r["answer"] or "")[:70]))
con.close()
