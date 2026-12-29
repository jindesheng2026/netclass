import sqlite3, json
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
bad = json.load(open(r"E:\jin\netclass\data\_p24_bad.json", encoding="utf-8"))
ph = ",".join("?"*len(bad))
still = c.execute(f"SELECT COUNT(*) FROM questions WHERE id IN ({ph}) AND pickable=1", bad).fetchone()[0]
print("标坏仍在池:", still)
print("pool pickable:", c.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0])
print("opts_bad:", c.execute("SELECT COUNT(*) FROM questions WHERE COALESCE(opts_bad,0)=1").fetchone()[0])
# 截尾 5 条仍在池
for qid in (1873613,1879537,2203151,2207705,1875820):
    r = c.execute("SELECT pickable,opts_bad,options FROM questions WHERE id=?", (qid,)).fetchone()
    print(qid, "pickable", r[0], "opts_bad", r[1], r[2][:60])
