import sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for r in c.execute("select name, sql from sqlite_master where tbl_name='question_fp'"):
    print(r)
print("plan:", c.execute("explain query plan select q.id from questions q join question_fp f on f.qid=q.id where q.has_answer=1").fetchall())
