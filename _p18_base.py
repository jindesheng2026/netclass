import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
cur = c.cursor()
for col in ("opts_bad","txt_bad","pickable","has_answer","is_final"):
    n = cur.execute(f"SELECT COUNT(*) FROM questions WHERE COALESCE({col},0)=1").fetchone()[0]
    print(col, n)
print("pool(pickable=1):", cur.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0])
print("total:", cur.execute("SELECT COUNT(*) FROM questions").fetchone()[0])
# reason 列样例
r = cur.execute("SELECT txt_reason, cond_reason FROM questions WHERE COALESCE(opts_bad,0)=1 LIMIT 3").fetchall()
for x in r: print(x)
