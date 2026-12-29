# -*- coding: utf-8 -*-
import sqlite3, os, datetime, json
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
cur.execute("""CREATE TABLE IF NOT EXISTS _r99_bak(id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")
ts=datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

STEM="小刚同学在做作业时，不小心将方程 3(x−3)−■=x+1 中的一个常数涂黑了，在询问老师后，老师告诉她方程的解是 x=7，请问这个被涂黑的常数■是（　　）"
OPT=json.dumps(["A．6","B．5","C．4","D．1"],ensure_ascii=False)
ANS="C"
ANA=("本题主要考查了方程的解，解题的关键是掌握使方程两边相等的未知数的值是方程的解。\n"
"解：将 x=7 代入 3(x−3)−■=x+1 得：3×(7−3)−■=7+1，12−■=8，解得：■=4。\n"
"故选：C。")

FIX={2210932:{"stem":STEM,"options":OPT,"answer":ANS,"analysis":ANA}}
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
