# -*- coding: utf-8 -*-
import sqlite3, os, datetime
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
cur.execute("""CREATE TABLE IF NOT EXISTS _r99_bak(id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")
ts=datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

STEM=("点 A、B 在数轴上分别表示有理数 a、b，A、B 两点之间的距离表示为 AB，在数轴上 A、B 两点之间的距离 AB=|a−b|．利用数形结合的思想回答下列问题：【IMG:p740090_p5_1.png】\n"
"(1) 数轴上表示 2 和 10 两点之间的距离是______，数轴上表示 2 和 −10 的两点之间的距离是______；\n"
"(2) 数轴上表示 x 和 −2 的两点之间的距离表示为______；\n"
"(3) 若 x 表示一个有理数，|x−1|+|x+3| 有最小值吗？若有，请求出最小值，若没有写出理由．\n"
"(4) 若 x 表示一个有理数，求 |x+4|+|x−5|+|x+6| 的最小值．")
ANS="(1) 8；12　(2) |x+2|　(3) |x−1|+|x+3| 有最小值，最小值为 4　(4) 11"
ANA=("本题主要考查数轴、绝对值，理解绝对值的几何意义是解题的关键。\n"
"(1) 依据数轴上 A、B 两点间距离 AB=|a−b| 求解；\n"
"(2) 依据数轴上两点间距离 AB=|a−b| 求解；\n"
"(3) |x−1|+|x+3| 表示数轴上 x 与 1、x 与 −3 两点之间的距离和，当 x 在 −3 与 1 之间（含端点）时距离和最小，最小值为 1−(−3)=4；\n"
"(4) |x+4|+|x−5|+|x+6| 表示数轴上 x 与 −4、x 与 5、x 与 −6 三点之间的距离和，零点为 −6、−4、5，当 x=−4 时距离和最小。\n"
"(1) 解：|10−2|=8；|2−(−10)|=12；\n"
"(2) 解：x 与 −2 的距离为 |x−(−2)|=|x+2|；\n"
"(3) 解：|x−1|+|x+3| 有最小值，当 −3≤x≤1 时取最小值 4；\n"
"(4) 解：当 x=−4 时，最小值为 5−(−4)+(−4)−(−6)=11。")

FIX={2130509:{"stem":STEM,"answer":ANS,"analysis":ANA}}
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
