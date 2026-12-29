# -*- coding: utf-8 -*-
import sqlite3, os, datetime
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
c.execute("""CREATE TABLE IF NOT EXISTS _r87_bak(
  id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# ---- #2129341 ----
stem1=("（2023春·湖南怀化·七年级溆浦县第一中学校考期中）已知关于 x，y 的二元一次方程组 "
"a₁x＋b₁y＝c₁，a₂x＋b₂y＝c₂ 的解为 x＝2，y＝−1，则关于 x，y 的方程组 "
"a₁(x＋2022)＋b₁(y−2022)＝c₁，a₂(x＋2022)＋b₂(y−2022)＝c₂ 的解是____．")
ans1="x＝−2020，y＝2021"
ana1=("【分析】设 x＋2022＝m，y−2022＝n，可得 m＝2，n＝−1，即可求解．\n"
"【详解】解：设 x＋2022＝m，y−2022＝n，\n"
"由 a₁(x＋2022)＋b₁(y−2022)＝c₁，a₂(x＋2022)＋b₂(y−2022)＝c₂ 得 "
"a₁m＋b₁n＝c₁，a₂m＋b₂n＝c₂．\n"
"因为方程组 a₁x＋b₁y＝c₁，a₂x＋b₂y＝c₂ 的解为 x＝2，y＝−1，\n"
"所以 m＝2，n＝−1 是方程组 a₁m＋b₁n＝c₁，a₂m＋b₂n＝c₂ 的解，\n"
"所以 x＋2022＝2，y−2022＝−1，\n"
"解得 x＝−2020，y＝2021．\n"
"【点睛】本题主要考查了解二元一次方程组，掌握用换元、整体代换方法解方程组是解题的关键．")

# ---- #1968495 ----
stem2="方程 x＋5＝(1)/(2)(x＋3) 的解是____．"
ans2="x＝－7"

def bak(qid,field,new):
    old=c.execute(f"SELECT {field} v FROM questions WHERE id=?",(qid,)).fetchone()['v']
    c.execute("INSERT INTO _r87_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",(qid,field,old,new,ts))
    c.execute(f"UPDATE questions SET {field}=? WHERE id=?",(new,qid))
    print("bak",qid,field,"ok")

bak(2129341,"stem",stem1)
bak(2129341,"answer",ans1)
bak(2129341,"analysis",ana1)
bak(1968495,"stem",stem2)
bak(1968495,"answer",ans2)
c.commit(); c.close()
print("done",ts)
