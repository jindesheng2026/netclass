# -*- coding: utf-8 -*-
import sqlite3, time
con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
t = time.time()
con.isolation_level = None
con.execute("VACUUM")
print("VACUUM 完成 %.0fs" % (time.time() - t))
print("question_count=0 的卷：%d" % con.execute("select count(*) from resources where coalesce(question_count,0)=0").fetchone()[0])
print("resources 总数：%d" % con.execute("select count(*) from resources").fetchone()[0])
print("questions 总数：%d" % con.execute("select count(*) from questions").fetchone()[0])
con.close()
