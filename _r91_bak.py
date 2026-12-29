# -*- coding: utf-8 -*-
import sqlite3, os, datetime
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data/app.db",timeout=900000); c.row_factory=sqlite3.Row
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

c.execute("""CREATE TABLE IF NOT EXISTS _r91_bak(
  id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")

fixes = {
 1293744: {
   "stem": "(8)/(27) 的立方根是_____．",
   "answer": "(2)/(3)．",
   "analysis": "【分析】直接根据立方根的定义求解．\n【详解】解：(8)/(27) 的立方根为 (2)/(3)．\n故答案为 (2)/(3)．\n【点睛】本题考查了立方根：若一个数的立方等于 a，那么这个数叫 a 的立方根，记作 ∛a．",
 },
 1955370: {
   "stem": "平方根是 ±(1)/(3) 的数是______．",
   "answer": "(1)/(9)．",
   "analysis": "【分析】本题考查平方根，根据平方根的定义求解即可．\n【详解】解：∵ (±(1)/(3))²＝(1)/(9)，\n∴ (1)/(9) 的平方根是 ±(1)/(3)，即平方根是 ±(1)/(3) 的是 (1)/(9)．\n故答案为：(1)/(9)．",
 },
}

for qid, fields in fixes.items():
    row=c.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    if not row: print("MISSING",qid); continue
    for fld,new in fields.items():
        old=row[fld]
        c.execute("INSERT INTO _r91_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",
                  (qid,fld,old,new,ts))
        c.execute(f"UPDATE questions SET {fld}=? WHERE id=?",(new,qid))
        print(f"#{qid} {fld}  old={str(old)[:40]!r} -> new={str(new)[:40]!r}")
c.commit()
print("backup + update done")
c.close()
