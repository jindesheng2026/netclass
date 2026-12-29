# -*- coding: utf-8 -*-
import os, sys, sqlite3
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
import app
c=sqlite3.connect(r"data\app.db",timeout=900)
stem,imgs,ans=c.execute("SELECT stem,images,answer FROM questions WHERE id=1562612").fetchone()
app.url_for=lambda endpoint,**kw:"/m/%(rid)s/%(fn)s"%kw
with app.app.app_context():
    print(app.render_q(stem,512881))
    print("answer",ans,"images",imgs)
c.close()
