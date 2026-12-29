# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("学员审核状态:")
for r in c.execute("SELECT id, username, name, approved FROM users WHERE role='student'"):
    print(" ", r)
