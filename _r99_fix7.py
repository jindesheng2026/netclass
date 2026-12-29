# -*- coding: utf-8 -*-
import sqlite3, os, datetime, json
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
cur.execute("""CREATE TABLE IF NOT EXISTS _r99_bak(id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")
ts=datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

STEM=("（24-25 七年级下·上海黄浦·期末）如图，地面上有不在同一直线上的 A，B，C 三点，一只青蛙位于地面异于 A，B，C 的 P 点，"
"第一步青蛙从 P 跳到 P 关于 A 的对称点 P₁，第二步从 P₁ 跳到 P₁ 关于 B 的对称点 P₂，第三步从 P₂ 跳到 P₂ 关于 C 的对称点 P₃，"
"第四步从 P₃ 跳到 P₃ 关于 A 的对称点 P₄…以下跳法类推，青蛙至少跳几步回到原处 P．（　　）\n【IMG:p743344_p17_2.png】")
OPT=json.dumps(["A．4","B．5","C．6","D．8"],ensure_ascii=False)
ANS="C"
ANA=("本题考查点与点对称的定义与应用，由已知条件，根据轴对称的性质画图解答，理解 A 是 P 与 P₁ 的中点，则 P 与 P₁ 关于点 A 对称是正确解答本题的关键．\n"
"解：如图：\n\n"
"根据题意：A 是 P 与 P₁ 的中点；B 是 P₁ 与 P₂ 的中点；C 是 P₂ 与 P₃ 的中点；\n"
"依此类推，跳至第 5 步时，所处位置与点 P 关于 C 对称；\n"
"故再有一步，可以回到原处 P．\n"
"所以至少要跳 6 步回到原处 P．\n"
"故选：C．\n【IMG:p743344_p84_1.png】")

FIX={2228615:{"stem":STEM,"options":OPT,"answer":ANS,"analysis":ANA}}
for qid,fields in FIX.items():
    row=cur.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    for field,new in fields.items():
        old=row[field]
        cur.execute("INSERT INTO _r99_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",(qid,field,old,new,ts))
        cur.execute(f"UPDATE questions SET {field}=? WHERE id=?",(new,qid))
        print(f"#{qid} {field} 已备份并写库")
con.commit()
for label,sql in [("total","SELECT COUNT(*) FROM questions"),("opts_bad","SELECT COUNT(*) FROM questions WHERE COALESCE(opts_bad,0)=1"),("pickable","SELECT COUNT(*) FROM questions WHERE pickable=1")]:
    print(label,cur.execute(sql).fetchone()[0])
con.close()
