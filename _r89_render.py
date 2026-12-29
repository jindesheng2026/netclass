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
    for qid in (1749805,1749801,1702090,1924192):
        r=cur.execute("SELECT resource_id rid,stem,answer,analysis FROM questions WHERE id=?",(qid,)).fetchone()
        print("\n===== #%s rid=%s ====="%(qid,r["rid"]))
        for fld in ("stem","answer","analysis"):
            html=app.render_q(r[fld], r["rid"])
            tags=[t for t in ("mfrac","mnum","mden","sub","sup") if t in html]
            print(f"[{fld}] tags={tags}")
            if fld in ("stem","answer"):
                print("  HTML:", html[:300])
con.close()
