import sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
names = [r[0] for r in c.execute("select name from sqlite_master where type='table' order by name")]
for n in names:
    cols = [r[1] for r in c.execute("pragma table_info(%s)" % n)]
    if any(k in cols for k in ("user_id","uid","owner_id","student_id")):
        print("%-22s %s" % (n, [k for k in cols if k in ("user_id","uid","owner_id","student_id")]))
