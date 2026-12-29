# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT); os.chdir(ROOT)
import app, config
DB=os.path.join(ROOT,"data","app.db")
app.url_for=lambda endpoint,**kw:"/m/%(rid)s/%(fn)s"%kw
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()

def show(i):
    r=cur.execute("SELECT id,resource_id,stem FROM questions WHERE id=?",(i,)).fetchone()
    if not r: print(i,"未找到"); return
    with app.app.app_context():
        html=app.render_q(r["stem"], r["resource_id"])
    imgs=re.findall(r'<img[^>]*>',html)
    print(f"#{r['id']} rid={r['resource_id']} 图{len(imgs)}")
    for im in imgs[:6]:
        st=re.search(r'style="([^"]*)"',im)
        cls=re.search(r'q-img (\w+)',im)
        print("   ",cls.group(1) if cls else "?", st.group(1) if st else "")

for i in ["1696740","1706434","1706450","1295224","1696682"]:
    show(i)
con.close()
