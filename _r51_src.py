# -*- coding: utf-8 -*-
import sqlite3, os, sys, pdfplumber
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900); c.execute("PRAGMA busy_timeout=900000")
p=c.execute("SELECT path,name FROM resources WHERE id=737813").fetchone()
print(p)
c.close()
path=p[0]
with pdfplumber.open(path) as pdf:
    print("pages:",len(pdf.pages))
    for i,pg in enumerate(pdf.pages):
        t=pg.extract_text() or ""
        if "同伴" in t or "4a" in t or "0 ≤ a" in t:
            print(f"\n===== p{i+1} =====")
            print(t)
