# -*- coding: utf-8 -*-
import sqlite3, os, sys, datetime
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000)
c.execute("""CREATE TABLE IF NOT EXISTS _r83_bak(id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")
ts=datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
old=c.execute("SELECT stem,answer,analysis,images FROM questions WHERE id=1846805").fetchone()
print("OLD stem:",repr(old[0])); print("OLD ans:",repr(old[1])); print("OLD ana:",repr(old[2])); print("OLD img:",repr(old[3]))

new_stem=("下面是多项式 x³+y³ 因式分解的部分过程：\n"
 "解：原式＝x³+x²y−x²y+y³（第一步）\n"
 "＝（x³+x²y）−（x²y−y³）（第二步）\n"
 "＝x²(x+y)−y(x²−y²)（第三步）\n"
 "＝x²(x+y)−y(x+y)(x−y)（第四步）\n"
 "＝__________．\n"
 "阅读以上解题过程，解答下列问题：\n"
 "（1）在上述的因式分解过程中，用到因式分解的方法有__________．（至少写出两种方法）\n"
 "（2）在横线继续完成对本题的因式分解．\n"
 "（3）请你尝试用以上方法对多项式 8x³−1 进行因式分解．")
new_ans="（1）提公因式法，公式法，分组分解法；（2）(x+y)(x²−xy+y²)；（3）(2x−1)(4x²+2x+1)"
new_ana=("【分析】（1）根据题意可得因式分解的方法为提公因式法，公式法，分组分解法；"
 "（2）根据第四步的结果提公因式法因式分解即可；（3）根据题中的多项式 x³+y³ 因式分解方法求解即可．\n"
 "【详解】（1）因式分解的方法为提公因式法，公式法，分组分解法；\n"
 "（2）原式＝x²(x+y)−y(x+y)(x−y)（第四步）＝(x+y)(x²−xy+y²)；\n"
 "（3）8x³−1＝(2x)³−1＝(2x)³−(2x)²+(2x)²−1＝[(2x)³−(2x)²]+[(2x)²−1]"
 "＝(2x)²(2x−1)+(2x+1)(2x−1)＝(2x−1)[(2x)²+2x+1]＝(2x−1)(4x²+2x+1)．\n"
 "【点睛】本题考查了因式分解，掌握因式分解的方法是解题的关键．")
new_imgs="[]"

for f,o,n in (("stem",old[0],new_stem),("answer",old[1],new_ans),("analysis",old[2],new_ana),("images",old[3],new_imgs)):
    c.execute("INSERT INTO _r83_bak VALUES(?,?,?,?,?)",(1846805,f,o,n,ts))
c.execute("UPDATE questions SET stem=?,answer=?,analysis=?,images=? WHERE id=1846805",(new_stem,new_ans,new_ana,new_imgs))
c.commit()
v=c.execute("SELECT stem,answer,analysis,images FROM questions WHERE id=1846805").fetchone()
print("\nNEW stem:\n",v[0]); print("NEW ans:",v[1]); print("NEW ana:\n",v[2]); print("NEW img:",v[3])
c.close()
