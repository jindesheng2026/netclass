# -*- coding: utf-8 -*-
import sqlite3, os, json, datetime
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data/app.db",timeout=900000); c.row_factory=sqlite3.Row
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
c.execute("""CREATE TABLE IF NOT EXISTS _r91_bak(
  id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")

qid=1288704
row=c.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
new_stem="坐标平面内，将点 A(a,1) 向右平移两个单位长度后恰好与点 B(−4,b) 关于原点对称，则 a+b 的值为（）"
new_opts=["5","−5","3","1"]
new_images=[]

for fld,new in (("stem",new_stem),("options",json.dumps(new_opts,ensure_ascii=False)),("images",json.dumps(new_images,ensure_ascii=False))):
    old=row[fld]
    c.execute("INSERT INTO _r91_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",(qid,fld,old,new,ts))
    c.execute(f"UPDATE questions SET {fld}=? WHERE id=?",(new,qid))
    print(f"#{qid} {fld}\n  old={str(old)[:80]!r}\n  new={str(new)[:80]!r}")
c.commit()
c.close()
