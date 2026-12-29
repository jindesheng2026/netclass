# -*- coding: utf-8 -*-
import sqlite3, datetime
DB=r"E:\jin\netclass\data\app.db"
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
A=("""本题主要考查解一元一次不等式，严格遵循解不等式的基本步骤是关键，尤其需要注意不等式两边都乘以或除以同一个负数时不等号方向要改变．
解：解不等式 2x − a > −3，得 x > (a−3)/(2)；
由数轴知不等式的解集为 x > −1，
∴ (a−3)/(2) = −1，解得 a = 1，
故答案为：1．""")
qid="1272093"
old=cur.execute("SELECT analysis FROM questions WHERE id=?",(qid,)).fetchone()["analysis"]
cur.execute("UPDATE questions SET analysis=? WHERE id=?",(A,qid))
cur.execute("INSERT INTO _r94_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",(qid,"analysis",old,A,ts))
print(f"#{qid} 解析回填完成, 旧长度={len(old or '')}, 新长度={len(A)}")
con.commit(); con.close()
