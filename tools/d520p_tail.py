# -*- coding: utf-8 -*-
import sqlite3, os, re
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
JUNK=re.compile(r"【\s*(答案|解析|解答|分析|详解|考点|点睛|点评)\s*】|答案\s*[:：]|解析\s*[:：]|故答案为|故选|巩固训练|题型\s*[一二三四五六七八九十\d]|课堂练习|第\s*\d+\s*页|更多资料|电子版|扫码|二维码")
rows=con.execute("""SELECT q.id,q.answer,q.analysis FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.flag='tail_relic_clean' AND f.active=1 AND q.pickable=1""").fetchall()
resid=[]; clean=0
for r in rows:
    if JUNK.search(r["answer"] or "") or JUNK.search(r["analysis"] or ""): resid.append(r)
    else: clean+=1
print("tail_relic_clean 总",len(rows),"已干净",clean,"残留",len(resid))
for r in resid[:12]:
    print("  #%d 答:%r 析:%r"%(r["id"],(r["answer"] or "")[:26],(r["analysis"] or "")[:26]))
con.close()
