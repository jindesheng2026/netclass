import sqlite3, json
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
cur = c.cursor()
for qid in (1873613,):
    r = cur.execute("SELECT stem,options,analysis,images,seq FROM questions WHERE id=?", (qid,)).fetchone()
    print("seq", r[4])
    print("STEM", r[0])
    print("IMAGES", r[3])
    print("ANS", r[2][:300])
