# -*- coding: utf-8 -*-
import sqlite3, os, datetime
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
c.execute("""CREATE TABLE IF NOT EXISTS _r85_bak(
  id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")

# ---- #2110349 ----
r=c.execute("SELECT id,stem,answer,analysis FROM questions WHERE id=2110349").fetchone()
new_stem1="关于 x, y 的多项式 (1)/(2)xy −πx² +3 的次数是____．"
new_ans1="二"
new_ana1=("【分析】根据根据多项式的定义进行判断即可．\n"
          "【解答】解：(1)/(2)xy −πx² +3 是二次三项式，π 是常数，故答案为：二．\n"
          "【点评】本题考查多项式的定义，掌握 π 是常数是正确解答的前提．")
for fld,old,new in [("stem",r['stem'],new_stem1),("answer",r['answer'],new_ans1),("analysis",r['analysis'],new_ana1)]:
    c.execute("INSERT INTO _r85_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",(r['id'],fld,old,new,ts))
c.execute("UPDATE questions SET stem=?,answer=?,analysis=? WHERE id=?",(new_stem1,new_ans1,new_ana1,r['id']))

# ---- #2108356 ----
r2=c.execute("SELECT id,stem,answer,analysis FROM questions WHERE id=2108356").fetchone()
new_stem2="某日中午，气温由早晨的零下 2℃上升了 9℃，傍晚又下降了 4℃，这天傍晚气温是____℃．"
new_ans2="3"
new_ana2=("【分析】气温上升用加，下降用减，列出算式后进行有理数的加减混合运算．\n"
          "【解答】解：根据题意列算式得，−2+9−4＝−6+9＝3．即这天傍晚北方某地的气温是 3℃．\n"
          "故答案为：3．\n"
          "【点评】此题主要考查正负数在实际生活中的意义，所以学生在学这一部分时一定要联系实际，不能死学．")
for fld,old,new in [("stem",r2['stem'],new_stem2),("answer",r2['answer'],new_ans2),("analysis",r2['analysis'],new_ana2)]:
    c.execute("INSERT INTO _r85_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",(r2['id'],fld,old,new,ts))
c.execute("UPDATE questions SET stem=?,answer=?,analysis=? WHERE id=?",(new_stem2,new_ans2,new_ana2,r2['id']))

c.commit()
for qid in (2110349,2108356):
    v=c.execute("SELECT stem,answer,analysis,qtype FROM questions WHERE id=?",(qid,)).fetchone()
    print("="*50,qid,v['qtype'])
    print("STEM:",v['stem']); print("ANS:",v['answer']); print("ANA:",v['analysis'][:160])
c.close()
