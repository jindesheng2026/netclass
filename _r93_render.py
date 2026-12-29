# -*- coding: utf-8 -*-
import sqlite3, sys, re
sys.path.insert(0, r"E:\jin\netclass")
import app
c=sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory=sqlite3.Row
app.url_for=lambda endpoint,**kw:"/m/%(rid)s/%(fn)s"%kw
ids=[1924192,1839234,2112066,1876826,2259555,2259571,2147359,1869262]
with app.app.app_context():
    for i in ids:
        r=c.execute("select * from questions where id=?",(i,)).fetchone()
        rid=r["resource_id"]
        for f in ("stem","answer","analysis"):
            html=app.render_q(r[f] or "", rid, opt=False)
            html=re.sub(r"<img[^>]*>","[IMG]",html)
            print("#%d %s: %s"%(i,f,html[:230]))
        if r["options"]:
            print("   OPT:",r["options"])
        print("-"*70)
