# -*- coding: utf-8 -*-
import sqlite3, json, datetime
DB=r"E:\jin\netclass\data\app.db"
IDS=["1271974","1272093","1282443","1292774","1864612","1968495","1288704","1696682"]
FIELDS=["stem","options","answer","analysis","images"]
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
cur.execute("""CREATE TABLE IF NOT EXISTS _r94_bak(
  id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")
con.commit()
cur.execute("DELETE FROM _r94_bak")
con.commit()
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
for i in IDS:
    r=cur.execute(f"SELECT {','.join(FIELDS)} FROM questions WHERE id=?",(i,)).fetchone()
    if not r: print("#",i,"不存在"); continue
    for f,v in zip(FIELDS,r):
        cur.execute("INSERT INTO _r94_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",
                    (i,f, None if v is None else str(v), None, ts))
con.commit()
n=cur.execute("SELECT COUNT(*) c FROM _r94_bak").fetchone()["c"]
print("备份行数:",n)
con.close()
