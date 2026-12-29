# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print(c.execute("select id, user_id, grade, subject, title, created_at from paper_drafts order by id").fetchall())
print("662:", c.execute("select * from paper_drafts where id=662").fetchall())
