# -*- coding: utf-8 -*-
import sqlite3
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
for rid in (738869, 738870):
    con.execute("delete from question_fp where qid in (select id from questions where resource_id=?)", (rid,))
    con.execute("delete from questions where resource_id=?", (rid,))
    con.execute("delete from ingest_pending where rid=?", (rid,))
    con.execute("delete from resources where id=?", (rid,))
con.commit()
print("已清理测试卷 738869 / 738870")
print("questions:", con.execute("select count(*) from questions").fetchone()[0])
print("resources:", con.execute("select count(*) from resources where path like '%.TEST%'").fetchone()[0], "条测试资源残留")
print("ingest_pending:", con.execute("select count(*) from ingest_pending").fetchone()[0])
print("question_fp:", con.execute("select count(*) from question_fp").fetchone()[0])
print("orphan_fp:", con.execute("select count(*) from question_fp where qid not in (select id from questions)").fetchone()[0])
con.execute("VACUUM")
con.close()
print("VACUUM done")
