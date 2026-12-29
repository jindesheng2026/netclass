# -*- coding: utf-8 -*-
import sqlite3, os, sys, time
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900); c.execute("PRAGMA busy_timeout=900000")
qid=1942530
stem="""如下表，被开方数 x 的小数点位置移动和它的算术平方根 √x 的小数点位置移动符合一定规律．若 √x = 0.21，√44100 = 210，则 x 的值为 ．
x ... 0.0001 0.01 1 100 10000 ...
√x ... 0.01 0.1 1 10 100 ..."""
answer="0.0441"
analysis="""解：由表可知，被开方数 x 的小数点向左（右）移动2n（n 为正整数）位，则它的算术平方根 √x 的小数点向左（右）移动n位，
∵210 的小数点向左移动 3 位，可以得到0.21，且 √x = 0.21，√44100 = 210，
∴44100 的小数点向左移动 6 位，可以得到 x，∴x 的值为 0.0441．故答案为：0.0441．"""
new={"stem":stem,"answer":answer,"analysis":analysis}
ts=time.strftime("%Y-%m-%d %H:%M:%S")
for f,v in new.items():
    c.execute(f"UPDATE questions SET {f}=? WHERE id=?",(v,qid))
    c.execute("UPDATE _r69_bak SET new=?,ts=? WHERE id=? AND field=?",(v,ts,qid,f))
c.commit()
r=c.execute("SELECT stem,answer,analysis FROM questions WHERE id=?",(qid,)).fetchone()
print("stem:",r[0]); print("ans:",r[1]); print("ana:",r[2])
c.close()
