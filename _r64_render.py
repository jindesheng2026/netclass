# -*- coding: utf-8 -*-
import os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
import sqlite3, app
c=sqlite3.connect(r"data\app.db",timeout=900)
r=c.execute("SELECT stem FROM questions WHERE id=1277581").fetchone()
stem=r[0]
app.url_for = lambda endpoint, **kw: "/m/%(rid)s/%(fn)s" % kw
with app.app.app_context():
    html=app.render_q(stem,26151)
import re
for m in re.finditer(r'<img[^>]+>',html):
    print(m.group(0))
c.close()
