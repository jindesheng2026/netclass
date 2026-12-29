# -*- coding: utf-8 -*-
import sqlite3, datetime
DB=r"E:\jin\netclass\data\app.db"
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
qid="1864612"
ANA=("作一个角等于已知角的步骤：先以 O 为圆心、任意长为半径画弧 EF，分别交 OA、OB 于 E、F（④）；"
     "再以 C 为圆心、OE 长为半径画弧 MN，交 OB 于点 M（①）；然后以 M 为圆心、EF 长为半径画弧，交 MN 于点 D（③）；"
     "最后作射线 CD，则 ∠BCD＝∠AOB（②）。故正确作图顺序为 ④﹣①﹣③﹣②，选 C。")
old=cur.execute("SELECT analysis FROM questions WHERE id=?",(qid,)).fetchone()["analysis"]
cur.execute("UPDATE questions SET analysis=? WHERE id=?",(ANA,qid))
cur.execute("INSERT INTO _r94_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",(qid,"analysis",old,ANA,ts))
print(f"#{qid} 解析回填完成, 旧长度={len(old or '')}, 新长度={len(ANA)}")
con.commit(); con.close()
