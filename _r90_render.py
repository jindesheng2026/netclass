# -*- coding: utf-8 -*-
import sqlite3, sys, io
sys.stdout=io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, r"E:\jin\netclass")
import app
DB=r"E:\jin\netclass\data\app.db"
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
cur=con.cursor()
app.url_for=lambda endpoint,**kw:"/m/%(rid)s/%(fn)s"%kw
with app.app.app_context():
    for qid in (1887538,1928054,1893279,1896569):
        r=cur.execute("SELECT resource_id rid,stem,answer,analysis,options FROM questions WHERE id=?",(qid,)).fetchone()
        print("\n===== #%s ====="%qid)
        for fld in ("stem","answer","analysis","options"):
            v=r[fld]
            if not v: continue
            html=app.render_q(v, r["rid"])
            tags=[t for t in ("mfrac","mnum","mden","sub","sup","q-table") if t in html]
            print(f"[{fld}] tags={tags}")
            if fld in ("answer","options"): print("  HTML:", html[:260])
con.close()
