import sqlite3, sys
sys.path.insert(0, r"E:\jin\netclass")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
r = c.execute("select id,path,name,ext from resources where id=734287").fetchone()
print("resource:", r)
for tbl in ("_d445_bak", "_d445_b2_bak", "_d445b_bak", "_d442_bak", "_d435_bak"):
    try:
        rows = c.execute("select * from %s where id=1721028" % tbl).fetchall()
    except Exception as e:
        print(tbl, "ERR", e); continue
    print(tbl, len(rows))
    for x in rows:
        print("  ", x)
