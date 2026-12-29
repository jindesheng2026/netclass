# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r"E:\jin\netclass")
import db, win32com.client as win32
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    path = c.execute("select r.path from questions q join resources r on r.id=q.resource_id where q.id=2114407").fetchone()[0]
OUT = r"E:\jin\netclass\data\export\_q2114407.pdf"
app = win32.gencache.EnsureDispatch("Word.Application")
app.Visible = False
doc = app.Documents.Open(path, ReadOnly=True)
doc.SaveAs(OUT, FileFormat=17)
doc.Close(False)
app.Quit()
print("→", OUT, os.path.getsize(OUT))
