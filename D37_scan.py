# -*- coding: utf-8 -*-
import os, sys, sqlite3, json, re, csv, time
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config, app
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
con.row_factory=sqlite3.Row
guards={}
for t,col in (('golden_truth','qid'),('manual_block','qid'),('answers','question_id')):
    try:
        guards[t]=set(r[0] for r in con.execute('select %s from %s'%(col,t)))
    except Exception as e:
        guards[t]=set(); print(t,'ERR',e)
def isguard(q):
    return q in guards['golden_truth'] or q in guards['manual_block'] or q in guards['answers']

hints=app.FIG_HINTS
rows=con.execute("""select id,resource_id,stem,images from questions
  where pickable=1 and images<>'[]'""").fetchall()
print('在池有图题',len(rows))
t0=time.time()
hit=[]; scanned=0
for r in rows:
    q=r['id']
    if isguard(q): continue
    stem=r['stem'] or ''
    if not any(h in stem for h in hints): continue
    try: imgs=json.loads(r['images'] or '[]')
    except: continue
    if not imgs: continue
    rid=r['resource_id']
    for fn in imgs:
        p=os.path.join(config.MEDIA_DIR,str(rid),app._media_name(fn))
        if not os.path.exists(p): continue
        if app._wmf_size(rid,fn): continue
        w,h=app._img_px(rid,fn)
        if not h: continue
        asp=w/float(h)
        if not (h<=350 and (h<=120 or asp>=3.0)): continue
        if app._img_color(rid,fn)>=0.05: continue
        sg,rk=app._img_ink(rid,fn)
        geo=(asp<3.0 and w>=150 and 50<=h<=130 and 0.95<=asp<=3.0)
        if asp>=3.0 and sg<2 and not geo:
            em=max(0.85,h*0.0031) if rk>=0.8 else 2.5
            em=min(3.2,em)
            if em<=1.2:
                ln=app._img_textlines(rid,fn)
                hit.append((q,rid,fn,w,h,round(asp,2),sg,round(rk,2),ln,round(em,2),stem[:60]))
        scanned+=1
con.close()
print('扫描图',scanned,'命中(宽扁低em+图提示)',len(hit),'耗时%.1fs'%(time.time()-t0))
os.makedirs(r'E:\jin\netclass\scratch\D37',exist_ok=True)
with open(r'E:\jin\netclass\scratch\D37\D37_wide_flat_eq.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f)
    w.writerow(['qid','rid','fn','w','h','asp','seg','rowratio','lines','em','stem'])
    w.writerows(hit)
# 按 rid 聚集
from collections import Counter
c=Counter(x[1] for x in hit)
print('涉及卷',len(c),'top',c.most_common(10))
for x in hit[:15]: print(x)
