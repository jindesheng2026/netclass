# -*- coding: utf-8 -*-
import sqlite3, os, sys, datetime
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000)
c.execute("""CREATE TABLE IF NOT EXISTS _r79_bak(id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")
ts=datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
old=c.execute("SELECT stem,answer,analysis FROM questions WHERE id=1283556").fetchone()

new_stem=("根据表中的数据填空：\n"
 "当 x＝1 时，2x+1＝3，√(x)＝1，³√(x)＝1；\n"
 "当 2x+1＝17 时，x＝____，√(x)＝____，³√(x)＝____．")
new_ans="8，2√(2)，2"
new_ana=("【分析】先计算出 x 的值，再求算术平方根和立方根即可．\n"
 "【解答】解：∵2x+1＝17，∴x＝8，∴√(x)＝√(8)＝2√(2)，³√(8)＝2．\n"
 "故答案为：8，2√(2)，2．\n"
 "【点评】本题考查了算术平方根和立方根，熟练掌握算术平方根和立方根的定义是关键．")

for f,o,n in (("stem",old[0],new_stem),("answer",old[1],new_ans),("analysis",old[2],new_ana)):
    c.execute("INSERT INTO _r79_bak VALUES(?,?,?,?,?)",(1283556,f,o,n,ts))
c.execute("UPDATE questions SET stem=?,answer=?,analysis=? WHERE id=1283556",(new_stem,new_ans,new_ana))
c.commit()
print(c.execute("SELECT stem,answer,analysis FROM questions WHERE id=1283556").fetchone())
c.close()
