# -*- coding: utf-8 -*-
import sqlite3, os, datetime, json
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
c.execute("""CREATE TABLE IF NOT EXISTS _r86_bak(
  id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")

r=c.execute("SELECT id,stem,answer,analysis,images FROM questions WHERE id=1967995").fetchone()
new_stem="解方程组：(3x+2y)/(3)＝(5y+12x)/(3)＝−1．"
new_ans="x＝1，y＝−3"
new_ana=("【分析】连等式可拆为两个方程，联立求解．\n"
         "【解答】解：由题意得\n"
         "3x+2y＝−3，\n"
         "12x+5y＝−3．\n"
         "①×4−②，得 3y＝−9，y＝−3；代入①，得 3x−6＝−3，x＝1．\n"
         "所以方程组的解为 x＝1，y＝−3．")
new_images=json.dumps(["p738552_020.png"],ensure_ascii=False)

for fld,old,new in [("stem",r['stem'],new_stem),("answer",r['answer'],new_ans),
                    ("analysis",r['analysis'],new_ana),("images",r['images'],new_images)]:
    c.execute("INSERT INTO _r86_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",(r['id'],fld,old,new,ts))
c.execute("UPDATE questions SET stem=?,answer=?,analysis=?,images=? WHERE id=?",
          (new_stem,new_ans,new_ana,new_images,r['id']))
c.commit()
v=c.execute("SELECT stem,answer,analysis,images,qtype FROM questions WHERE id=1967995").fetchone()
print("STEM:",v['stem']); print("ANS:",v['answer']); print("ANA:",v['analysis']); print("IMG:",v['images'],v['qtype'])
c.close()
