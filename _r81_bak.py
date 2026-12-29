# -*- coding: utf-8 -*-
import sqlite3, os, sys, datetime
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000)
c.execute("""CREATE TABLE IF NOT EXISTS _r81_bak(id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")
ts=datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
old=c.execute("SELECT stem,answer,analysis FROM questions WHERE id=2259557").fetchone()
print("OLD stem:",repr(old[0])); print("OLD ans:",repr(old[1])); print("OLD ana:",repr(old[2]))

new_stem=("分类讨论思想是数学的重要思想，在学习有理数的过程中，也深有感受！\n"
 "(1) 当 ab<0 时，若 b>0，|a|<|b|，则 a+b____0；\n"
 "(2) 当 abc<0 时，若 ab>0，则 c____0；\n"
 "(3) 已知 a，b，c 是非零有理数，则 a/|a|+b/|b|+c/|c|=____；")
new_ans=">；<；±3 或 ±1"
new_ana=("【解析】（1）解：∵ab<0 时，b>0，∴a<0，∵|a|<|b|，∴a+b>0，故答案为：>；\n"
 "（2）∵abc<0，ab>0，∴c<0，故答案为：<；\n"
 "（3）对 a，b，c 的取值情况分类讨论如下：\n"
 "当 a，b，c 都是正数时，a/|a|+b/|b|+c/|c|=3；\n"
 "当 a，b，c 都是负数时，a/|a|+b/|b|+c/|c|=−3；\n"
 "当 a，b，c 中有两个正数、一个负数时，a/|a|、b/|b|、c/|c| 中有两个 1、一个 −1，所以和为 1；\n"
 "当 a，b，c 中有两个负数、一个正数时，a/|a|、b/|b|、c/|c| 中有一个 1、两个 −1，所以和为 −1；\n"
 "∴a/|a|+b/|b|+c/|c| 的值为 ±3 或 ±1，故答案为：±3 或 ±1．")

for f,o,n in (("stem",old[0],new_stem),("answer",old[1],new_ans),("analysis",old[2],new_ana)):
    c.execute("INSERT INTO _r81_bak VALUES(?,?,?,?,?)",(2259557,f,o,n,ts))
c.execute("UPDATE questions SET stem=?,answer=?,analysis=? WHERE id=2259557",(new_stem,new_ans,new_ana))
c.commit()
v=c.execute("SELECT stem,answer,analysis FROM questions WHERE id=2259557").fetchone()
print("\nNEW stem:",repr(v[0])); print("NEW ans:",repr(v[1])); print("NEW ana:",repr(v[2]))
c.close()
