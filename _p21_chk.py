import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
cur = c.cursor()
for qid in (2140516, 2140603, 1875820):
    r = cur.execute("SELECT stem,options,answer,analysis FROM questions WHERE id=?", (qid,)).fetchone()
    print("="*24, qid, "ans", r[2])
    print("STEM", r[0][:90])
    print("OPT", r[1])
    print("ANS", (r[3] or "")[:180])
