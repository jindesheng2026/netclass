# -*- coding: utf-8 -*-
import sqlite3, sys, io
sys.stdout=io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, r"E:\jin\netclass")
import app
app.url_for=lambda endpoint,**kw:"/m/%(rid)s/%(fn)s"%kw
with app.app.app_context():
    for t in ["AD⃗=a⃗+(1)/(2)b⃗", "y₁=y₂", "x²−2x+8"]:
        print(repr(t), "->", app.render_q(t, 734627))
