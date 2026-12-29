# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"E:\jin\netclass")
import db
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    path = c.execute("select r.path from questions q join resources r on r.id=q.resource_id where q.id=2114407").fetchone()[0]
print("源:", path)
try:
    import win32com.client as win32
    print("win32com OK")
except Exception as e:
    print("win32com 不可用:", e)
