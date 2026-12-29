import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
cur = c.cursor()
for qid in (1879537, 1207494):
    r = cur.execute("SELECT stem,options,answer,analysis FROM questions WHERE id=?", (qid,)).fetchone()
    print("="*24, qid, "ans", r[2])
    print("STEM", r[0][:120])
    print("OPT", r[1])
    print("ANS", r[3][:260])
