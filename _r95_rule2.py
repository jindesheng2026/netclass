# -*- coding: utf-8 -*-
import sqlite3, sys, os
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT); os.chdir(ROOT)
import pick_rules
DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
ids=["1247533","1036556","1927497","2102431"]
cond=pick_rules.cond("q","r.subject")
# 旁路 opts_bad 与 txt_bad 两条坏标记，只看题面其余规则
cond2=" AND ".join(x for x in cond.split(" AND ") if "opts_bad" not in x and "txt_bad" not in x)
for i in ids:
    row=cur.execute("SELECT (CASE WHEN (%s) THEN 1 ELSE 0 END) ok FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.id=?"%cond2,(i,)).fetchone()
    print(f"#{i} 旁路坏标记后规则判={row['ok']}")
con.close()
