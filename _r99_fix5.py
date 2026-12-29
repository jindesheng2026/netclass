# -*- coding: utf-8 -*-
import sqlite3, os, datetime
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
cur.execute("""CREATE TABLE IF NOT EXISTS _r99_bak(id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")
ts=datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

STEM="−1/5 的倒数是______，比较大小：−1/3 ____ −1/4．（填上“＞”或“＜”或“＝”）"
ANS="−5；＜"
ANA=("此题主要考查倒数以及有理数大小比较的方法。倒数：乘积是 1 的两数互为倒数；有理数大小比较：两个负数，绝对值大的其值反而小。\n"
"解：−1/5 的倒数是 −5；\n"
"∵|−1/3|=1/3，|−1/4|=1/4，而 1/3>1/4，∴−1/3<−1/4。\n"
"故答案为：−5；＜。")

FIX={2210672:{"stem":STEM,"answer":ANS,"analysis":ANA}}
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
