# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, random, re, collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config, app
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rids=[r['resource_id'] for r in db.execute("SELECT DISTINCT resource_id FROM questions WHERE pickable=1 AND images<>'[]'")]
random.seed(11); sample=random.sample(rids,30)
fig=eq=0; fig_big=[]; eq_tiny=[]
for rid in sample:
    rows=db.execute("SELECT stem,options,analysis,images FROM questions WHERE resource_id=?",(rid,)).fetchall()
    names=set()
    for r in rows:
        try:
            for n in json.loads(r['images']): names.add(n)
        except: pass
    for n in names:
        pw,ph=app._img_px(rid,n)
        if not pw or not ph or app._wmf_size(rid,n): continue
        asp=pw/float(ph)
        if not(ph<=350 and (ph<=120 or asp>=3.0)): continue
        if app._img_color(rid,n)>=0.05: continue
        with app.app.test_request_context('/'):
            html=app.render_q('【IMG:%s】'%n,rid)
        m=re.search(r'class="([^"]*)"[^>]*style="([^"]*)"',html)
        if not m: continue
        cls,st=m.group(1),m.group(2)
        if 'fig' in cls:
            fig+=1
            w=re.search(r'width:(\d+)px',st)
            if w and int(w.group(1))>360: fig_big.append((rid,n,pw,ph,w.group(1)))
        else:
            eq+=1
            if '0.85em' in st: eq_tiny.append((rid,n,pw,ph))
print('fig块',fig,'eq行内',eq,'fig超宽>360',len(fig_big),'eq仍0.85',len(eq_tiny))
for x in fig_big[:10]: print('BIG',x)
for x in eq_tiny[:10]: print('TINY',x)
db.close()
