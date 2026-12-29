# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
import app
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
app.url_for=lambda endpoint,**kw:"/m/%(rid)s/%(fn)s"%kw
with app.app.app_context():
    for qid in (2129341,1968495):
        r=c.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
        print("="*70); print(qid,"qtype",r['qtype'])
        for f in ("stem","answer","analysis"):
            html=app.render_q(r[f],r['resource_id'])
            print(f"--- {f} ---")
            print(html[:1200])
c.close()
