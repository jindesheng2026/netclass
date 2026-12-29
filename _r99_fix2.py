# -*- coding: utf-8 -*-
import sqlite3, os, datetime
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
cur.execute("""CREATE TABLE IF NOT EXISTS _r99_bak(id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")
ts=datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

STEM=("""新定义：若一元一次方程的解在一元一次不等式组解集范围内，则称该一元一次方程为该不等式组的“相依方程”。例如：方程 x−1=3 的解为 x=4，而不等式组 {x−1>1；x−2<3} 的解集为 2<x<5，不难发现 x=4 在 2<x<5 的范围内，所以方程 x−1=3 是不等式组 {x−1>1；x−2<3} 的“相依方程”。
(1) 在方程①6(x+2)−(x+4)=23；②9x−3=0；③2x−3=0 中，不等式组 {2x−1>x+1；3(x−2)−x≤4} 的“相依方程”是______；（填序号）
(2) 若关于 x 的方程 3x−k=6 是不等式组 {(3x+1)/2>x①；(x−1)/2≥(2x+1)/3−1②} 的“相依方程”，求 k 的取值范围；
(3) 若关于 x 的方程 (x−4m)/2=−2 是关于 x 的不等式组 {2x+3>m①；x−m≤2m+1②} 的“相依方程”，且此时不等式组有 5 个整数解，试求 m 的取值范围。""")

ANS="(1)①；(2) −9<k≤−3；(3) 1≤m<4/3"

ANA=("""【分析】本题考查解一元一次不等式组、一元一次方程的解，理解材料中不等式组的“相依方程”是解题的关键。
(1) 分别解三个一元一次方程与不等式组，再根据新定义作判断；
(2) 分别解不等式组与方程，再根据新定义列不等式组 −1<(k+6)/3≤1，解不等式组可得答案；
(3) 先解不等式组可得 (m−3)/2<x≤3m+1，再根据此时不等式组有 5 个整数解，令整数的值为 n，n+1，n+2，n+3，n+4，再求解 −6/5<n<1/5，而 n 为整数，则 n=−1 或 0，分两种情况讨论，从而可得答案。
【详解】
(1) 解：①6(x+2)−(x+4)=23，整理得 5x=15，解得 x=3；
②9x−3=0，解得 x=1/3；
③2x−3=0，解得 x=3/2；
不等式组 {2x−1>x+1；3(x−2)−x≤4}，解 2x−1>x+1 得 x>2，解 3(x−2)−x≤4 得 x≤5，所以解集为 2<x≤5；
根据新定义，方程①是不等式组的“相依方程”。故答案为：①。
(2) 解：不等式组 {(3x+1)/2>x①；(x−1)/2≥(2x+1)/3−1②}，由①得 x>−1，由②得 x≤1，所以解集为 −1<x≤1；
∵3x−k=6，∴x=(k+6)/3；根据“相依方程”的含义可得 −1<(k+6)/3≤1，∴−3<k+6≤3，解得 −9<k≤−3。
(3) 解：不等式组 {2x+3>m①；x−m≤2m+1②}，由①得 x>(m−3)/2，由②得 x≤3m+1，∴解集为 (m−3)/2<x≤3m+1；
此时不等式组有 5 个整数解，令整数的值为 n，n+1，n+2，n+3，n+4，
∴ {n−1≤(m−3)/2<n；n+4≤3m+1<n+5}，即 {2n+1≤m<2n+3；(n+3)/3≤m<(n+4)/3}，
则 {2n+1<(n+4)/3；(n+3)/3<2n+3}，解得 −6/5<n<1/5，而 n 为整数，则 n=−1 或 0。
当 n=−1 时，{−1≤m<1；2/3≤m<1}，∴2/3≤m<1；
当 n=0 时，{1≤m<3；1≤m<4/3}，∴1≤m<4/3。
又∵(x−4m)/2=−2，解得 x=4m−4，根据“相依方程”的含义可得 {8m−8+3>m；4m−4−m≤2m+1}，解 8m−8+3>m 得 m>5/7，解 4m−4−m≤2m+1 得 m≤5，所以解集为 5/7<m≤5。
综上：1≤m<4/3。""")

FIX={1867747:{"stem":STEM,"answer":ANS,"analysis":ANA}}
for qid,fields in FIX.items():
    row=cur.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    if not row: print(f"#{qid} 缺"); continue
    for field,new in fields.items():
        old=row[field]
        cur.execute("INSERT INTO _r99_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",(qid,field,old,new,ts))
        cur.execute(f"UPDATE questions SET {field}=? WHERE id=?",(new,qid))
        print(f"#{qid} {field} 已备份并写库")
con.commit()
for label,sql in [("total","SELECT COUNT(*) FROM questions"),("opts_bad","SELECT COUNT(*) FROM questions WHERE COALESCE(opts_bad,0)=1"),("pickable","SELECT COUNT(*) FROM questions WHERE pickable=1")]:
    print(label,cur.execute(sql).fetchone()[0])
con.close()
