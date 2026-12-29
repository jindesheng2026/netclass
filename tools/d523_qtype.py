# -*- coding: utf-8 -*-
import sqlite3, os, collections
ROOT=r"E:\jin\netclass"
c=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
print(c.execute("SELECT qtype,COUNT(*) FROM questions WHERE pickable=1 GROUP BY qtype ORDER BY 2 DESC").fetchall())
# 判断题答案形态
print(c.execute("SELECT answer,COUNT(*) FROM questions WHERE qtype='judge' AND pickable=1 GROUP BY answer ORDER BY 2 DESC LIMIT 12").fetchall())
c.close()
