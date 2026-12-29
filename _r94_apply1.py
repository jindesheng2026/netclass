# -*- coding: utf-8 -*-
import sqlite3, datetime
DB=r"E:\jin\netclass\data\app.db"
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

A1282443=("""首先设至少答对 x 道题，则答对题的分数为 5x；错一题扣 2 分，两道题未答，所以答错 (18﹣x) 道，列出不等式即可求解．
解：设小明答对 x 道题，根据题意可得
5x﹣2(20﹣2﹣x)≥60，
解得：x ≥ (96)/(7)（即 13 又 (5)/(7)），
因为 x 是整数，所以 x 所取最小值为 14，
答：小明至少答对 14 道题，总分才不会低于 60 分．
本题考查一元一次不等式的应用，首先要明确题意，找到关键描述语即可解出所求的解．""")

A1292774=("""（1）根据题意，可得消防车的高为 DM 的长，再根据题中图形，可得云梯的长为 BB′ 的长．
（2）根据题意，可得 A′D 的长，再根据勾股定理，即可得到消防车在 A 处离楼房的距离；根据题意，可得 B′D 的长，再根据勾股定理，可得到 BD 的长，然后根据 AB = AD − BD，即可算出消防车两次救援移动的距离．
【小问 1 详解】
解：根据题意得：DM = 3m，BB′ = 10m，A′M = 9m；
故答案为：3；10；9．
【小问 2 详解】
解：由题意得 DM = 3m，AA′ = 10m，A′M = 9m，BB′ = 10m，B′M = 12m，
∴ A′D = A′M − DM = 9−3 = 6m，B′D = B′M − DM = 12−3 = 9m，
∴在 Rt△AA′D 中，AD = √(AA′² − A′D²) = √(10² − 6²) = 8m，
在 Rt△BB′D 中，BD = √(BB′² − B′D²) = √(10² − 9²) = √19 ≈ 4.36m，
∴ AB = AD − BD = 8 − 4.36 ≈ 3.6m，
∴消防车两次救援移动的距离约为 3.6m．
本题考查了数形结合思想、勾股定理等知识点，熟练运用数形结合思想是解本题的关键．""")

APPLY=[("1282443",A1282443),("1292774",A1292774)]
for qid,ana in APPLY:
    old=cur.execute("SELECT analysis FROM questions WHERE id=?",(qid,)).fetchone()["analysis"]
    cur.execute("UPDATE questions SET analysis=? WHERE id=?",(ana,qid))
    cur.execute("INSERT INTO _r94_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",
                (qid,"analysis",old,ana,ts))
    print(f"#{qid} 解析回填完成, 旧长度={len(old or '')}, 新长度={len(ana)}")
con.commit()
con.close()
