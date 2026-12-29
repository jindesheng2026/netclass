# -*- coding: utf-8 -*-
import sqlite3, os
ROOT = r"E:\jin\netclass"
con = sqlite3.connect(r"file:" + os.path.join(ROOT, "data", "app.db") + "?mode=ro", uri=True)
for r in con.execute("PRAGMA table_info(questions)"):
    print(r[1], r[2])
con.close()
