# -*- coding: utf-8 -*-
import sqlite3, os
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
for field in ("stem", "analysis"):
    v = c.execute(f"SELECT {field} FROM questions WHERE id=1953306").fetchone()[0]
    print(f"===== {field} 行结构 =====")
    for i, ln in enumerate((v or "").split("\n")):
        print(f"  {i}: {ln!r}")
c.close()
