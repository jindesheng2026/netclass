# -*- coding: utf-8 -*-
import sqlite3, os, sys, time
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
db=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(r"file:"+db+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
tot=con.execute("SELECT COUNT(*) c FROM questions").fetchone()["c"]
inb=con.execute("SELECT COUNT(*) c FROM questions WHERE pickable=1").fetchone()["c"]
out=tot-inb
print("总:",tot," 在池:",inb," 池外:",out)
# id 范围
r=con.execute("SELECT MIN(id) a,MAX(id) b,COUNT(DISTINCT id) d FROM questions").fetchone()
print("id 范围:",r["a"],"-",r["b"]," 去重:",r["d"])
# answer_tag_trim
for f in ("answer_tag_trim","issue_r12_dup"):
    for act in (1,0):
        n=con.execute("SELECT COUNT(*) c FROM quality_flags WHERE flag=? AND active=?",(f,act)).fetchone()["c"]
        print("  flag",f,"active",act,n)
# 备份表计数
print("备份表:",con.execute("SELECT COUNT(*) c FROM _d518_bak").fetchone()["c"])
# 最近修改：看 questions 有无 id > 785454 之类
con.close()
st=os.stat(db)
print("db mtime:",time.strftime("%H:%M:%S",time.localtime(st.st_mtime)))
