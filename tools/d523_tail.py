# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"
c=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
print("总题",c.execute("SELECT COUNT(*) FROM questions").fetchone()[0])
print("在池",c.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0])
print("池外",c.execute("SELECT COUNT(*) FROM questions WHERE pickable=0").fetchone()[0])
print("在池有答案",c.execute("SELECT COUNT(*) FROM questions WHERE pickable=1 AND has_answer=1").fetchone()[0])
c.close()
