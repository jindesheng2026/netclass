# -*- coding: utf-8 -*-
import sqlite3, os, sys, datetime
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000)
c.execute("""CREATE TABLE IF NOT EXISTS _r82_bak(id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")
ts=datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
old=c.execute("SELECT stem,answer,analysis,images FROM questions WHERE id=2105244").fetchone()
print("OLD stem:",repr(old[0])); print("OLD ans:",repr(old[1])); print("OLD ana:",repr(old[2])); print("OLD img:",repr(old[3]))

new_stem="把多项式 −1 − x³ − (1)/(2)x²y³ + 3xy² 按 x 的升幂排列为____．"
new_ans="−1 + 3xy² − (1)/(2)x²y³ − x³"
new_ana=("【分析】本题考查了对多项式的应用，注意：排列时带着项前面的符号．按 x 的指数从小到大的顺序排列即可．\n"
 "【详解】解：把多项式 −1 − x³ − (1)/(2)x²y³ + 3xy² 按 x 的升幂排列为 −1 + 3xy² − (1)/(2)x²y³ − x³，"
 "故答案为：−1 + 3xy² − (1)/(2)x²y³ − x³．")
new_imgs="[]"

for f,o,n in (("stem",old[0],new_stem),("answer",old[1],new_ans),("analysis",old[2],new_ana),("images",old[3],new_imgs)):
    c.execute("INSERT INTO _r82_bak VALUES(?,?,?,?,?)",(2105244,f,o,n,ts))
c.execute("UPDATE questions SET stem=?,answer=?,analysis=?,images=? WHERE id=2105244",(new_stem,new_ans,new_ana,new_imgs))
c.commit()
v=c.execute("SELECT stem,answer,analysis,images FROM questions WHERE id=2105244").fetchone()
print("\nNEW stem:",repr(v[0])); print("NEW ans:",repr(v[1])); print("NEW ana:",repr(v[2])); print("NEW img:",repr(v[3]))
c.close()
