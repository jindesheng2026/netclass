# -*- coding: utf-8 -*-
import sqlite3, datetime
DB=r"E:\jin\netclass\data\app.db"
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
APPLY=[
 ("1288704",
  "将点 A(a,1) 向右平移两个单位长度后得到点 (a+2,1)；该点与点 B(−4,b) 关于原点对称，"
  "故两点坐标互为相反数，即 a+2 = 4，1 = −b，解得 a = 2，b = −1，所以 a+b = 2+(−1) = 1，故选 D。"),
 ("1968495",
  "移项并合并同类项：x + 5 = (1)/(2)(x+3)，去分母得 2x + 10 = x + 3，移项得 2x − x = 3 − 10，"
  "解得 x = −7。"),
]
for qid,ana in APPLY:
    old=cur.execute("SELECT analysis FROM questions WHERE id=?",(qid,)).fetchone()["analysis"]
    cur.execute("UPDATE questions SET analysis=? WHERE id=?",(ana,qid))
    cur.execute("INSERT INTO _r94_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",(qid,"analysis",old,ana,ts))
    print(f"#{qid} 解析回填完成, 旧长度={len(old or '')}, 新长度={len(ana)}")
con.commit(); con.close()
