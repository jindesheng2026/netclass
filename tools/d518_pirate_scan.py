# -*- coding: utf-8 -*-
import sqlite3, os, re
ROOT = r"E:\jin\netclass"
con = sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro", uri=True)
con.row_factory = sqlite3.Row
PIR = re.compile(r"反盗版维权声明|独家资源|律师事务所|反盗版")
rows=con.execute("SELECT id,resource_id,qtype,stem,answer FROM questions WHERE pickable=1").fetchall()
hit=[]
for r in rows:
    blob=" ".join([r["stem"] or "",r["answer"] or ""])
    if PIR.search(blob): hit.append((r["id"],r["resource_id"],r["qtype"],(r["stem"] or "")[:50].replace("\n"," "),(r["answer"] or "")[:40].replace("\n"," ")))
print("反盗版声明水印:", len(hit))
for x in hit[:25]: print("  #%d rid=%s [%s] 干:%s | 答:%s" % x)
con.close()
