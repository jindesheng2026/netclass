# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass")
import app
c=sqlite3.connect(r"data/app.db"); c.row_factory=sqlite3.Row
app.url_for=lambda endpoint,**kw:"/m/%(rid)s/%(fn)s"%kw
with app.app.app_context():
    for qid in (1293744,1955370):
        r=c.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
        rid=r["resource_id"]
        print("="*60)
        print(f"#{qid} ans={r['answer']!r}")
        for fld in ("stem","answer","analysis"):
            html=app.render_q(r[fld],rid)
            mfrac=html.count("<mfrac"); mnum=html.count("<mnum"); mden=html.count("<mden")
            print(f"  [{fld}] mfrac={mfrac} mnum={mnum} mden={mden}")
            print("   HTML:",html[:160])
c.close()
