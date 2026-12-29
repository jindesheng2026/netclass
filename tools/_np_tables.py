# -*- coding: utf-8 -*-
import sqlite3, sys, json, time, os
sys.stdout.reconfigure(encoding="utf-8")
DB = r"E:\jin\netclass\data\app.db"
c = sqlite3.connect(DB)
tabs = [r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")]
print("含 qid/question 的表:", [t for t in tabs if 'q' in t.lower()])
for t in tabs:
    cols = [r[1] for r in c.execute("PRAGMA table_info(%s)" % t)]
    hit = [x for x in cols if x in ('qid', 'question_id')]
    if hit:
        print("  ", t, hit, c.execute("SELECT COUNT(*) FROM %s" % t).fetchone()[0])
