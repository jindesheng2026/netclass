# -*- coding: utf-8 -*-
import sqlite3, os, sys, time
sys.path.insert(0, r"E:\jin\netclass")
import qa
DB = r"E:\jin\netclass\data\app.db"
con = sqlite3.connect(DB, timeout=120)
con.row_factory = sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")
r = con.execute("SELECT * FROM questions WHERE id=1202729").fetchone()
findings = [{"qid": 1202729, "rid": r["resource_id"], "flag": "stem_has_ans", "sev": 2,
             "detail": "D517 留档：题干棋子符号（士/相/炮名）被抽成空格，棋盘图在位、答案解析完整，符号层丢失观察"}]
qa.save(con, findings, source="d517")
con.commit()
for x in con.execute("SELECT flag,sev,active FROM quality_flags WHERE qid=1202729"):
    print(dict(x))
con.close()
