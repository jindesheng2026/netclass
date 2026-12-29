# -*- coding: utf-8 -*-
import sqlite3
DB=r"E:\jin\netclass\data\app.db"
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
# 标志组合分布
rows=cur.execute("""SELECT opts_bad,pickable,is_final,COUNT(*) n FROM questions
  GROUP BY opts_bad,pickable,is_final ORDER BY n DESC""").fetchall()
for r in rows:
    print(f"opts={r['opts_bad']} pick={r['pickable']} final={r['is_final']} n={r['n']}")
print("---- 4道待回池当前 ----")
for i in ["1247533","1036556","1927497","2102431"]:
    r=cur.execute("SELECT id,opts_bad,pickable,is_final,txt_reason FROM questions WHERE id=?",(i,)).fetchone()
    print(f"#{r['id']} opts={r['opts_bad']} pick={r['pickable']} final={r['is_final']} reason='{r['txt_reason']}'")
con.close()
