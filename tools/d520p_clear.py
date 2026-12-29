# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"
DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB, timeout=180000)
con.execute("PRAGMA busy_timeout=300000"); con.row_factory=sqlite3.Row
cur=con.execute("""UPDATE quality_flags SET active=0 WHERE flag='answer_tag_trim' AND active=1
  AND qid IN (SELECT id FROM questions WHERE pickable=1)""")
con.commit()
print("清标",cur.rowcount)
con.close()
