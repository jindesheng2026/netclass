# -*- coding: utf-8 -*-
import sqlite3, os, json
DB=os.path.join(r"E:\jin\netclass","data","app.db")
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()

def q(sql,args=()):
    return cur.execute(sql,args).fetchall()

print("== resources 字段取值 ==")
for col in ["stage","subject","category","ext","quality","parse_status"]:
    rows=q(f"SELECT {col} v, COUNT(*) n FROM resources GROUP BY {col} ORDER BY n DESC LIMIT 20")
    print(f"\n[{col}]")
    for r in rows:
        print("  ",repr(r["v"]),r["n"])

print("\n== 题量按 stage × subject (join) ==")
rows=q("""SELECT res.stage, res.subject, COUNT(*) n,
  SUM(CASE WHEN q.pickable=1 THEN 1 ELSE 0 END) pick,
  SUM(CASE WHEN q.is_final=1 THEN 1 ELSE 0 END) fin,
  SUM(CASE WHEN q.has_answer=1 THEN 1 ELSE 0 END) ha
  FROM questions q LEFT JOIN resources res ON res.id=q.resource_id
  GROUP BY res.stage,res.subject ORDER BY n DESC LIMIT 40""")
for r in rows:
    print("  ",repr(r["stage"]),repr(r["subject"]),"total",r["n"],"pick",r["pick"],"fin",r["fin"],"ha",r["ha"])
con.close()
