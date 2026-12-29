import sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for n, in c.execute("select name from sqlite_master where type='table' order by name"):
    cols = [r[1] for r in c.execute("pragma table_info(%s)" % n)]
    print("%-22s %s" % (n, ",".join(cols)[:110]))
