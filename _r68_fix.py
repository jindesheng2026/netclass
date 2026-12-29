# -*- coding: utf-8 -*-
import sqlite3, os, sys, time, json
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900); c.execute("PRAGMA busy_timeout=900000")
qid=1968281
stem="如果 【IMG:p738576_015.png】 ，那么 【IMG:p738576_016.png】 比 【IMG:p738576_017.png】 大（）"
images=json.dumps(["p738576_015.png","p738576_016.png","p738576_017.png"],ensure_ascii=False)
analysis="若 a>1，则 a²>1；又 a>0，两边同除以 a 得 a>1/a，故说法正确。"
new={"stem":stem,"images":images,"analysis":analysis}
ts=time.strftime("%Y-%m-%d %H:%M:%S")
for f,v in new.items():
    c.execute(f"UPDATE questions SET {f}=? WHERE id=?",(v,qid))
    c.execute("UPDATE _r68_bak SET new=?,ts=? WHERE id=? AND field=?",(v,ts,qid,f))
c.commit()
r=c.execute("SELECT qtype,stem,answer,analysis,images FROM questions WHERE id=?",(qid,)).fetchone()
print("qtype:",r[0]); print("stem:",r[1]); print("ans:",r[2]); print("ana:",r[3]); print("img:",r[4])
c.close()
