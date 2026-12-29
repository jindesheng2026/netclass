# -*- coding: utf-8 -*-
import sqlite3, os, re, csv, random
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=list(con.execute("""SELECT q.id,q.stem,q.answer FROM quality_flags f JOIN questions q ON q.id=f.qid
WHERE f.flag='stem_head_trim' AND f.source='d522' AND f.active=1""").fetchall())
print("已剥前缀标",len(rows))
PRE=re.compile(u"^\s*[（(]?\s*(?:本小)?题\s*满分\s*\d+\s*分")
bad=[r for r in rows if PRE.match(r["stem"] or "")]
print("前缀残留",len(bad))
random.seed(1); sample=random.sample(rows,15)
for r in sample: print("  #%d S=%s"%(r["id"],repr((r["stem"] or "")[:48])))
con.close()
