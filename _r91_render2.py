# -*- coding: utf-8 -*-
import sqlite3, os, re, sys
os.chdir(r"E:\jin\netclass")
import app
c=sqlite3.connect(r"data/app.db"); c.row_factory=sqlite3.Row
app.url_for=lambda endpoint,**kw:"/m/%(rid)s/%(fn)s"%kw
r=c.execute("SELECT * FROM questions WHERE id=?",(1288704,)).fetchone()
rid=r["resource_id"]
with app.app.app_context():
    print("=== STEM ===")
    print(app.render_q(r["stem"],rid,False))
    opts=__import__("json").loads(r["options"] or "[]")
    for i,o in enumerate(opts):
        print(f"=== OPT {chr(65+i)} ===")
        print(app.render_q(o,rid,True))
c.close()
