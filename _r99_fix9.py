# -*- coding: utf-8 -*-
import sqlite3, os, datetime
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
cur.execute("""CREATE TABLE IF NOT EXISTS _r99_bak(id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")
ts=datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

STEM="若 a^{3m}=8，则 a^{−m}=______．"
ANS="1/2"
ANA=("本题考查了幂的乘方以及负整数指数幂，根据题意得出 a^m=2，然后根据负指数幂进行计算即可求解．\n"
"解：∵ a^{3m}=(a^m)³=8=2³，∴ a^m=2，∴ a^{−m}=1/a^m=1/2。\n"
"故答案为：1/2。")

FIX={2178215:{"stem":STEM,"answer":ANS,"analysis":ANA}}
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
