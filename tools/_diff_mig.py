# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
import db
db.init_db()
import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
cols = [x[1] for x in c.execute("PRAGMA table_info(questions)")]
print("新列:", [x for x in cols if x.startswith('diff') or x == 'is_final'])
print("总题:", c.execute("SELECT COUNT(*) FROM questions").fetchone()[0])
