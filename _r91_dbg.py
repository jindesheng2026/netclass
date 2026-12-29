# -*- coding: utf-8 -*-
import sqlite3, os, re, json
os.chdir(r"E:\jin\netclass")
import app, config
c=sqlite3.connect(r"data/app.db"); c.row_factory=sqlite3.Row
app.url_for=lambda endpoint,**kw:"/m/%(rid)s/%(fn)s"%kw
rid=27264
fns=["p27264_014.png","p27264_015.png","p27264_016.png"]
r=c.execute("SELECT stem FROM questions WHERE id=?",(1288704,)).fetchone()
s=r["stem"]
with app.app.app_context():
    for fn in fns:
        px=app._img_px(rid,fn); sz=app._img_size(rid,fn); wmf=app._wmf_size(rid,fn)
        print(fn,"px=",px,"size=",sz,"wmf=",wmf,"is_formula=",app._wmf_is_formula(rid,fn),
              "kind=",app._img_kind(rid,fn),"ink=",app._img_ink(rid,fn),"hint=",app._figure_hint(s))
c.close()
