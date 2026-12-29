# -*- coding: utf-8 -*-
import sqlite3, datetime
DB=r"E:\jin\netclass\data\app.db"
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
qid="1271974"
NEW_ANS="60° 或 90° 或 120°"
NEW_ANA=("本题考查直角三角形与等腰三角形的性质、三角形内角和定理，解题关键是运用分类讨论思想，"
         "分三种情形分别画出图形，利用等腰三角形的性质求解；所求角为 60°、90° 或 120°。")
old_a=cur.execute("SELECT answer FROM questions WHERE id=?",(qid,)).fetchone()["answer"]
old_n=cur.execute("SELECT analysis FROM questions WHERE id=?",(qid,)).fetchone()["analysis"]
cur.execute("UPDATE questions SET answer=?, analysis=? WHERE id=?",(NEW_ANS,NEW_ANA,qid))
for f,old,new in [("answer",old_a,NEW_ANS),("analysis",old_n,NEW_ANA)]:
    cur.execute("INSERT INTO _r94_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",(qid,f,old,new,ts))
print("#1271974 答案转文本 + 解析骨架回填完成")
print("旧答案:",old_a)
con.commit(); con.close()
