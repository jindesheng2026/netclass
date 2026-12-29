# -*- coding: utf-8 -*-
import sqlite3, os, datetime
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
cur.execute("""CREATE TABLE IF NOT EXISTS _r99_bak(id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")
ts=datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

STEM="若不等式 (m−3)y−1>0（m 为常数，且 m≠3）的解集为 y<1/(m−3)，则 m 的取值范围是______．"
ANS="m<3"
ANA=("本题考查不等式的基本性质，掌握不等式两边同时乘以或除以同一个负数，不等号的方向改变是解题的关键．\n"
"解：由题可知，m−3<0，解得：m<3，故答案为：m<3．")

FIX={2229612:{"stem":STEM,"answer":ANS,"analysis":ANA}}
for qid,fields in FIX.items():
    row=cur.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    for field,new in fields.items():
        old=row[field]
        cur.execute("INSERT INTO _r99_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",(qid,field,old,new,ts))
        cur.execute(f"UPDATE questions SET {field}=? WHERE id=?",(new,qid))
        print(f"#{qid} {field} 已备份并写库")
con.commit()
for label,sql in [("total","SELECT COUNT(*) FROM questions"),("opts_bad","SELECT COUNT(*) FROM questions WHERE COALESCE(opts_bad,0)=1"),("pickable","SELECT COUNT(*) FROM questions WHERE pickable=1")]:
    print(label,cur.execute(sql).fetchone()[0])
con.close()
