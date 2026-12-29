# -*- coding: utf-8 -*-
import sqlite3, sys, io
sys.stdout=io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
cur=con.cursor()
for t in ("_r88_bak","_r87_bak"):
    try:
        cols=[(d[1],d[2]) for d in cur.execute(f"PRAGMA table_info({t})")]
        n=cur.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        print(t, "rows", n, cols)
        for x in cur.execute(f"SELECT * FROM {t} LIMIT 3"):
            print(dict(x))
    except Exception as e:
        print(t, "ERR", e)
con.close()
