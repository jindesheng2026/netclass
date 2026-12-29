# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
import app
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
app.url_for=lambda endpoint,**kw:"/m/%(rid)s/%(fn)s"%kw
with app.app.app_context():
    r=c.execute("SELECT * FROM questions WHERE id=?",(2127097,)).fetchone()
    print("qtype",r['qtype'],"ha",r['has_answer'],"pk",r['pickable'],"fin",r['is_final'])
    for f in ("stem","answer","analysis"):
        html=app.render_q(r[f],r['resource_id'])
        print("="*60,f)
        print(html)
c.close()
