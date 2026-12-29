# -*- coding: utf-8 -*-
import sqlite3, os, sys, datetime
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
DB=r"data\app.db"
c=sqlite3.connect(DB,timeout=900000); c.row_factory=sqlite3.Row
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
c.execute("""CREATE TABLE IF NOT EXISTS _r73_bak(
 id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")

qid=1282443
r=c.execute("SELECT id,stem,answer,qtype FROM questions WHERE id=?",(qid,)).fetchone()
old_stem=r['stem']
new_stem="在一次智力测验中有20道选择题，评分标准为：对1题给5分，错1题扣2分，不答题不给分也不扣分，小明有两道题未答，至少答对几道题，总分才不会低于60分？"
c.execute("INSERT INTO _r73_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",
          (qid,"stem",old_stem,new_stem,ts))
c.execute("UPDATE questions SET stem=? WHERE id=?",(new_stem,qid))
c.commit()
print("OLD:",repr(old_stem))
print("NEW:",repr(new_stem))
print("answer:",r['answer'],"qtype:",r['qtype'])
c.close()
