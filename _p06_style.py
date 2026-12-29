import sqlite3, json
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
cur = c.cursor()
rows = cur.execute("select id,options from questions where qtype='choice' and options like '%√%' and pickable=1 limit 8").fetchall()
for qid, opt in rows:
    print("-"*20, qid)
    for x in json.loads(opt):
        print("  ", repr(x[:60]))
