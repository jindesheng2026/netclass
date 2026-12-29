# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000)
new_ana=("【解析】（1）解：∵ab<0 时，b>0，∴a<0，∵|a|<|b|，∴a+b>0，故答案为：>；\n"
 "（2）∵abc<0，ab>0，∴c<0，故答案为：<；\n"
 "（3）对 a，b，c 的取值情况分类讨论如下：\n"
 "当 a，b，c 都是正数时，a/|a|+b/|b|+c/|c|=3；\n"
 "当 a，b，c 都是负数时，a/|a|+b/|b|+c/|c|=−3；\n"
 "当 a，b，c 中有两个正数、一个负数时，a/|a|、b/|b|、c/|c|中有两个 1、一个 −1，所以和为 1；\n"
 "当 a，b，c 中有两个负数、一个正数时，a/|a|、b/|b|、c/|c|中有一个 1、两个 −1，所以和为 −1；\n"
 "∴a/|a|+b/|b|+c/|c|的值为 ±3 或 ±1，故答案为：±3 或 ±1．")
c.execute("UPDATE questions SET analysis=? WHERE id=2259557",(new_ana,))
c.commit()
print(c.execute("SELECT analysis FROM questions WHERE id=2259557").fetchone()[0])
c.close()
