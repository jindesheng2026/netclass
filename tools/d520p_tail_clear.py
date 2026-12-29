# -*- coding: utf-8 -*-
import sqlite3, os, re
ROOT=r"E:\jin\netclass"
DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB, timeout=180000)
con.execute("PRAGMA busy_timeout=300000"); con.row_factory=sqlite3.Row
JUNK=re.compile(r"【\s*(答案|解析|解答|分析|详解|考点|点睛|点评)\s*】|答案\s*[:：]|解析\s*[:：]|故答案为|故选|巩固训练|题型\s*[一二三四五六七八九十\d]|课堂练习|第\s*\d+\s*页|更多资料|电子版|扫码|二维码")
rows=con.execute("""SELECT q.id,q.answer,q.analysis FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.flag='tail_relic_clean' AND f.active=1 AND q.pickable=1""").fetchall()
clean_ids=[r["id"] for r in rows if not (JUNK.search(r["answer"] or "") or JUNK.search(r["analysis"] or ""))]
con.executemany("UPDATE quality_flags SET active=0 WHERE flag='tail_relic_clean' AND qid=?",[(i,) for i in clean_ids])
con.commit()
print("清标",len(clean_ids),"残留留档",len(rows)-len(clean_ids))
con.close()
