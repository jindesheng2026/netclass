import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
pats = {
 "eq_u3000_deg": "stem LIKE '%＝　°%'",
 "eq_u3000_only": "stem LIKE '%＝　%' AND stem NOT LIKE '%＝　°%'",
 "paren_u3000": "stem LIKE '%（　）%'",
 "u3000_x2": "stem LIKE '%　　%'",
}
for k, w in pats.items():
    n = c.execute("select count(*) from questions where pickable=1 and " + w).fetchone()[0]
    nall = c.execute("select count(*) from questions where " + w).fetchone()[0]
    print(k, "pool", n, "all", nall)
row = c.execute("select count(*) from questions where pickable=1").fetchone()[0]
print("pool total", row)
