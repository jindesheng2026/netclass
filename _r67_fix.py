# -*- coding: utf-8 -*-
import sqlite3, os, sys, time, json
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900); c.execute("PRAGMA busy_timeout=900000")
qid=2109015
stem="""计算下列各题：
（1）(-1)²⁰¹⁹ + (1/2)⁻² − (3.14−π)⁰
（2）2018×2020 − 2019²
（3）(x+2)(x−2) − (x−2)²
（4）(a−b)²(a+b)²"""
answer="（1）2；（2）-1；（3）4x−8；（4）a⁴−2a²b²+b⁴．"
analysis="""（1）分别利用乘方，负指数幂，零指数幂进行化简，然后计算；
（2）利用平方差公式化简计算；
（3）利用平方差公式，完全平方公式进行化简，然后再合并同类项；
（4）利用平方差公式进行化简，然后再利用完全平方公式进行计算．
解：
（1）(-1)²⁰¹⁹ + (1/2)⁻² − (3.14−π)⁰ = (-1) + 4 − 1 = 2
（2）2018×2020 − 2019² = (2019−1)(2019+1) − 2019² = 2019² − 1 − 2019² = -1
（3）(x+2)(x−2) − (x−2)² = (x²−4) − (x²−4x+4) = x²−4−x²+4x−4 = 4x−8
（4）(a−b)²(a+b)² = (a−b)(a−b)(a+b)(a+b) = (a²−b²)(a²−b²) = a⁴−2a²b²+b⁴
本题考查了乘方，负指数幂，零指数幂，完全平方公式和平方差公式，能熟练应用相关性质是解题的关键．"""
new={"stem":stem,"answer":answer,"analysis":analysis,"qtype":"solve"}
ts=time.strftime("%Y-%m-%d %H:%M:%S")
for f,v in new.items():
    c.execute(f"UPDATE questions SET {f}=? WHERE id=?",(v,qid))
    c.execute("UPDATE _r67_bak SET new=?,ts=? WHERE id=? AND field=?",(v,ts,qid,f))
c.commit()
r=c.execute("SELECT qtype,stem,answer,analysis FROM questions WHERE id=?",(qid,)).fetchone()
print("qtype:",r[0]); print("stem:",r[1]); print("ans:",r[2]); print("ana:",r[3][:120])
c.close()
