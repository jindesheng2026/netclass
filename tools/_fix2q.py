# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
# seq12：PDF 原文「若关于x 的分式方程 (x+1)/x = 2，则该方程的解x 的值为____」，
# 抽取时分子分母被拆成独立行、分母和 =2 掉进下一题块
c.execute("update questions set stem=? where id=1287180",
          ("若关于 x 的分式方程 (x+1)/(x)= 2，则该方程的解 x 的值为 ____．",))
# seq13：被 seq12 吞掉的开头补回
c.execute("update questions set stem=? where id=1287181",
          ("如图所示的地面由正六边形和四边形两种地砖镶嵌而成，则∠ABC 的度数为 ____． 【IMG:p27078_p3_2.png】",))
c.commit()
for qid in (1287180, 1287181):
    print(qid, repr(c.execute("select stem from questions where id=?", (qid,)).fetchone()[0]))
