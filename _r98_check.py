# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, re
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT); os.chdir(ROOT)
import app
DB=os.path.join(ROOT,"data","app.db")
app.url_for=lambda endpoint,**kw:"/m/%(rid)s/%(fn)s"%kw
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
rows=cur.execute("SELECT id,resource_id,images,stem FROM questions WHERE images<>'[]' AND images IS NOT NULL LIMIT 8000").fetchall()
picked=[]
for r in rows:
    try: names=json.loads(r["images"] or "[]")
    except Exception: continue
    if len(names)>3: continue
    for fn in names:
        pw,ph=app._img_px(r["resource_id"],fn)
        if not pw or not ph: continue
        hw=pw/ph; wmf=app._wmf_size(r["resource_id"],fn)
        if wmf and wmf[1]<30 and pw>=70 and ph>=30 and hw>=1.8:
            picked.append((r["id"],r["resource_id"],fn,wmf[1],pw,ph))
            break
    if len(picked)>=4: break
for qid,rid,fn,wh,pw,ph in picked:
    rr=cur.execute("SELECT stem FROM questions WHERE id=?",(qid,)).fetchone()
    with app.app.app_context():
        html=app.render_q(rr["stem"],rid)
    im=re.search(r'<img[^>]*%s[^>]*>'%re.escape(fn),html)
    st=re.search(r'style="([^"]*)"',im.group(0)) if im else None
    print(f"#{qid} {fn} wmf高={wh} 位图={pw}x{ph} -> {st.group(1) if st else '无img'}")
con.close()
