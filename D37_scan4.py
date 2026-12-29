# -*- coding: utf-8 -*-
import csv, os, sys, sqlite3, json, struct, time
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
src=r'E:\jin\netclass\scratch\D37\D37_wide_cand.csv'
rows=list(csv.DictReader(open(src,encoding='utf-8-sig')))
small=[r for r in rows if int(r['h'])<=120]
print('总候选',len(rows),'h<=120 宽扁小图',len(small))
# 二次：复刻 D613 进档条件——无 wmf 兄弟、单色、sg<2、非 geo
import app
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
guard=set()
for t,col in (('golden_truth','qid'),('manual_block','qid'),('answers','question_id')):
    try: guard|=set(x[0] for x in con.execute('select %s from %s'%(col,t)))
    except Exception: pass
t0=time.time(); out=[]
for r in small:
    q=int(r['qid']); rid=r['rid']; fn=r['fn']
    if q in guard: continue
    if app._wmf_size(rid,fn): continue
    if app._img_color(rid,fn)>=0.05: continue
    w,h=int(r['w']),int(r['h']); asp=w/float(h)
    sg,rk=app._img_ink(rid,fn)
    geo=(asp<3.0 and w>=150 and 50<=h<=130 and 0.95<=asp<=3.0)
    if asp>=3.0 and sg<2 and not geo:
        em=max(0.85,h*0.0031) if rk>=0.8 else 2.5
        em=min(3.2,em)
        if em<=1.2:
            out.append((q,rid,fn,w,h,round(asp,2),sg,round(rk,2),round(em,2),r['stem']))
con.close()
print('复刻D613落eq低em',len(out),'耗时%.1fs'%(time.time()-t0))
with open(r'E:\jin\netclass\scratch\D37\D37_eq_lowem.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['qid','rid','fn','w','h','asp','seg','rk','em','stem']); w.writerows(out)
from collections import Counter
print('卷',len(set(x[1] for x in out)),Counter(x[1] for x in out).most_common(10))
for x in out[:20]: print(x)
