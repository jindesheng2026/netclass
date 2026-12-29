# -*- coding: utf-8 -*-
import sqlite3, re, app
DB=r"E:\jin\netclass\data\app.db"
app.url_for=lambda endpoint,**kw:"/m/%(rid)s/%(fn)s"%kw
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
for qid in ["1292774","1282443","1272093","1864612","1968495","1288704","1271974"]:
    r=cur.execute("SELECT resource_id,analysis FROM questions WHERE id=?",(qid,)).fetchone()
    with app.app.app_context():
        html=app.render_q(r["analysis"], r["resource_id"])
    bad=re.findall(r"[Äíìîï]|【IMG:[^】]*$", html)
    has_mfrac="mfrac" in html; has_sup="<sup>" in html
    print(f"#{qid} rid={r['resource_id']} mfrac={has_mfrac} sup={has_sup} 残文={bad or '无'} HTML长度={len(html)}")
con.close()
