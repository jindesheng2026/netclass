# -*- coding: utf-8 -*-
import sqlite3, os, sys, time
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.execute("PRAGMA busy_timeout=900000")
qid=1953034
stem="""若关于 x，y 的方程组
{2x−y=2m−1
 x−2y=n
的解满足 x+y=−2，则 9^(m)÷3^(n) 的值为 ．"""
answer="1/3"
analysis="""本题考查了加减消元法和同底数幂的除法，解题关键是准确求解方程组．
先根据方程组求得 2m−n=x+y+1，将 x+y=−2 代入，可得 2m−n=x+y+1=−1，然后化简 9^(m)÷3^(n) 得到 3^(2m−n)，然后即可求解．
解：{2x−y=2m−1①
     x−2y=n②
①−② 得：2m−n=x+y+1，
∵x+y=−2，
∴2m−n=x+y+1=−1，
∴9^(m)÷3^(n)=(3²)^m÷3^(n)=3^(2m)÷3^(n)=3^(2m−n)=3^(−1)=1/3，
故答案为：1/3．"""
new={"stem":stem,"answer":answer,"analysis":analysis}
ts=time.strftime("%Y-%m-%d %H:%M:%S")
for f,v in new.items():
    c.execute(f"UPDATE questions SET {f}=? WHERE id=?",(v,qid))
    c.execute("UPDATE _r71_bak SET new=?,ts=? WHERE id=? AND field=?",(v,ts,qid,f))
c.commit()
r=c.execute("SELECT stem,answer,analysis,qtype FROM questions WHERE id=?",(qid,)).fetchone()
print("qtype:",r[3])
print("stem:\n",r[0]); print("ans:",r[1]); print("ana:\n",r[2])
c.close()
