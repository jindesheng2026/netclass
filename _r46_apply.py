# -*- coding: utf-8 -*-
import sqlite3, os, sys, datetime, re
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")

STEM="""如图，直线 l₁ 的解析式为 y₁=−x+2，l₁ 与 x 轴交于点 B，直线 l₂：y₂=kx+b 经过点 D(0,5)，与直线 l₁ 交于点 C(−1,m)，且与 x 轴交于点 A．
(1) 直接写出点 C 的坐标；
(2) 求直线 l₂ 的解析式；
(3) 点 P 是直线 l₂ 上一点（不与点 A 重合），当 △PBC 与 △ABC 的面积相等时，求点 P 的坐标．
【IMG:p738463_p4_1.png】"""

ANS="""(1) C(−1,3)；
(2) y₂=2x+5；
(3) P((1)/(2),6)．"""

ANA="""（1）解：把 C(−1,m) 代入 y₁=−x+2，得 m=1+2=3，∴C(−1,3)；
（2）解：把 C(−1,3)、D(0,5) 代入 y₂=kx+b，得 −k+b=3，b=5，解得 k=2，b=5，∴y₂=2x+5；
（3）解：∵△PBC 与 △ABC 的面积相等，且点 P 与点 A 不重合，∴点 P 在点 C 上方，BC 为 △ABP 的中线，∴C 为 AP 的中点．
∵y₂=2x+5，∴当 y₂=2x+5=0 时，x=−(5)/(2)，∴A(−(5)/(2),0)，
∵C(−1,3)，∴P(−2+(5)/(2), 2×3)，即 P((1)/(2),6)．"""

APPLY="--apply" in sys.argv
c=sqlite3.connect(r"data\app.db",timeout=900); c.execute("PRAGMA busy_timeout=900000")
c.execute("""CREATE TABLE IF NOT EXISTS _r43_bak(id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")

old=c.execute("SELECT stem,answer,analysis FROM questions WHERE id=1965198").fetchone()
if not old: print("NOT FOUND"); sys.exit()
fields={"stem":STEM,"answer":ANS,"analysis":ANA}
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
for f,new in fields.items():
    o=old[["stem","answer","analysis"].index(f)]
    print("="*12,f,"\nOLD:",repr(o[:160]),"\nNEW:",repr(new[:160]))
    if APPLY:
        c.execute("INSERT INTO _r43_bak VALUES(?,?,?,?,?)",(1965198,f,o,new,ts))
        c.execute(f"UPDATE questions SET {f}=? WHERE id=1965198",(new,))
if APPLY:
    c.commit(); print("\nAPPLIED")
else:
    print("\nDRY RUN (加 --apply 写库)")
c.close()
