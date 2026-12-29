# -*- coding: utf-8 -*-
import sqlite3, os, json, datetime, sys
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

c.execute("""CREATE TABLE IF NOT EXISTS _r84_bak(
  id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")

r=c.execute("SELECT id,options FROM questions WHERE id=1864612").fetchone()
old_opts=json.loads(r['options'])
print("OLD:",old_opts)

new_opts=["①﹣②﹣③﹣④","③﹣②﹣④﹣①","④﹣①﹣③﹣②","④﹣③﹣①﹣②"]
print("NEW:",new_opts)

c.execute("INSERT INTO _r84_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",
          (r['id'],"options",json.dumps(old_opts,ensure_ascii=False),json.dumps(new_opts,ensure_ascii=False),ts))
c.execute("UPDATE questions SET options=? WHERE id=?",(json.dumps(new_opts,ensure_ascii=False),r['id']))
c.commit()

r2=c.execute("SELECT options,answer,qtype FROM questions WHERE id=1864612").fetchone()
print("VERIFY:",r2['options'],"| ans",r2['answer'],"|",r2['qtype'])
c.close()
