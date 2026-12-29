# -*- coding: utf-8 -*-
import sqlite3, os, sys, time
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.execute("PRAGMA busy_timeout=900000")
qid=1949183
stem="光在真空中的传播速度约为 3×10⁸ 米/秒，太阳光照射到某星球需要 2×10³ 秒，求该星球与太阳的距离（结果用科学记数法表示）"
answer="6×10¹¹米"
analysis="""本题主要考查了同底数幂的乘法运算，科学记数法，科学记数法的表现形式为 a×10n的形式，其中1 ≤ a < 10，n 为整数，确定 n 的值时，要看把原数变成 a 时，小数点移动了多少位，n的绝对值与小数点移动的位数相同，当原数绝对值大于等于 10 时，n 是正数，当原数绝对值小于 1时 n 是负数．
先由同底数幂的乘法运算法则计算，再写成科学记数法的形式即可．
解：由题意得， 3×10⁸ ×2×10³ = 6×10¹¹（米），
答：该星球与太阳的距离 6×10¹¹米．"""
new={"stem":stem,"answer":answer,"analysis":analysis}
ts=time.strftime("%Y-%m-%d %H:%M:%S")
for f,v in new.items():
    c.execute(f"UPDATE questions SET {f}=? WHERE id=?",(v,qid))
    c.execute("UPDATE _r70_bak SET new=?,ts=? WHERE id=? AND field=?",(v,ts,qid,f))
c.commit()
r=c.execute("SELECT stem,answer,analysis,qtype FROM questions WHERE id=?",(qid,)).fetchone()
print("qtype:",r[3])
print("stem:",r[0]); print("ans:",r[1]); print("ana:\n",r[2])
c.close()
