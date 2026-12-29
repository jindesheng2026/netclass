# -*- coding: utf-8 -*-
import sqlite3, os, sys, datetime, json
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000)
c.execute("""CREATE TABLE IF NOT EXISTS _r80_bak(id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")
ts=datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
old=c.execute("SELECT stem,answer,analysis,images FROM questions WHERE id=2132125").fetchone()
print("OLD stem:",repr(old[0])); print("OLD ana:",repr(old[2])); print("OLD img:",repr(old[3]))

new_stem="若 a^(m)=3，则 a^(3m)=____．"
new_ana=("【分析】根据幂的乘方的逆用计算即可．\n"
 "【详解】解：∵a^(m)=3，∴a^(3m)=(a^(m))³=3³=27．\n"
 "故答案为：27．\n"
 "【点睛】本题考查了幂的乘方法则：幂的乘方，底数不变，指数相乘，掌握幂的乘方法则是解题的关键．")
new_imgs="[]"

for f,o,n in (("stem",old[0],new_stem),("analysis",old[2],new_ana),("images",old[3],new_imgs)):
    c.execute("INSERT INTO _r80_bak VALUES(?,?,?,?,?)",(2132125,f,o,n,ts))
c.execute("UPDATE questions SET stem=?,analysis=?,images=? WHERE id=2132125",(new_stem,new_ana,new_imgs))
c.commit()
v=c.execute("SELECT stem,answer,analysis,images FROM questions WHERE id=2132125").fetchone()
print("\nNEW stem:",repr(v[0])); print("NEW ans:",repr(v[1])); print("NEW ana:",repr(v[2])); print("NEW img:",repr(v[3]))
c.close()
