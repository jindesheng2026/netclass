# -*- coding: utf-8 -*-
import sqlite3, os, sys, datetime
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000)
c.execute("""CREATE TABLE IF NOT EXISTS _r78_bak(id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")
ts=datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
old=c.execute("SELECT qtype FROM questions WHERE id=1956824").fetchone()[0]
print("old qtype",old)
c.execute("INSERT INTO _r78_bak VALUES(?,?,?,?,?)",(1956824,"qtype",old,"fill",ts))
c.execute("UPDATE questions SET qtype=? WHERE id=1956824",("fill",))
c.commit()
print("new",c.execute("SELECT qtype FROM questions WHERE id=1956824").fetchone()[0])
c.close()
