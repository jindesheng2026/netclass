# -*- coding: utf-8 -*-
import sqlite3, os, sys, datetime, json
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000)
c.execute("""CREATE TABLE IF NOT EXISTS _r77_bak(id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")
ts=datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

def bak(qid,field,old,new):
    c.execute("INSERT INTO _r77_bak VALUES(?,?,?,?,?)",(qid,field,old,new,ts))

# --- #1956824 ---
old=c.execute("SELECT stem,answer,analysis FROM questions WHERE id=1956824").fetchone()
new_stem="√(5)-2 的相反数是 ；√(5)-2 的绝对值是 ．"
new_ans="2-√(5)；√(5)-2"
new_ana=("本题主要考查了实数的性质，根据相反数和绝对值的定义求解即可．\n"
 "解：√(5)-2 的相反数是 2-√(5)；\n"
 "√(5)-2 的绝对值是 √(5)-2．\n"
 "故答案为：2-√(5)，√(5)-2．")
bak(1956824,"stem",old[0],new_stem)
bak(1956824,"answer",old[1],new_ans)
bak(1956824,"analysis",old[2],new_ana)
c.execute("UPDATE questions SET stem=?,answer=?,analysis=? WHERE id=1956824",(new_stem,new_ans,new_ana))

# --- #1291840 ---
old2=c.execute("SELECT stem,analysis,images FROM questions WHERE id=1291840").fetchone()
new_stem2="因式分解：8a³﹣6a²﹣2a．"
new_ana2=("【分析】先提出公因式，再利用十字相乘法进行因式分解，即可求解．\n"
 "【解答】解：8a³﹣6a²﹣2a＝2a（4a²﹣3a﹣1）＝2a（a﹣1）（4a+1）．\n"
 "【点评】本题主要考查了多项式的因式分解，熟练掌握多项式的因式分解方法——提公因式法、公式法、十字相乘法、分组分解法，并会结合多项式的特征，灵活选用合适的方法是解题的关键．")
new_imgs="[]"
bak(1291840,"stem",old2[0],new_stem2)
bak(1291840,"analysis",old2[1],new_ana2)
bak(1291840,"images",old2[2],new_imgs)
c.execute("UPDATE questions SET stem=?,analysis=?,images=? WHERE id=1291840",(new_stem2,new_ana2,new_imgs))

c.commit()
for q in (1956824,1291840):
    print(q,c.execute("SELECT stem,answer,analysis,images FROM questions WHERE id=?",(q,)).fetchone())
c.close()
