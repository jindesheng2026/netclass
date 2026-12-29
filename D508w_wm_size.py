# -*- coding: utf-8 -*-
import os,sys,sqlite3,re,collections,time
from PIL import Image
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
Image.MAX_IMAGE_PIXELS=None
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
ref=collections.defaultdict(list)
for r in c.execute("SELECT id,resource_id,images FROM questions WHERE images IS NOT NULL AND images<>''"):
    for fn in re.findall(r'[^\s"\[\],]+\.png',r['images'] or ''):
        ref[(r['resource_id'],fn)].append(r['id'])
c.close()
print('被引用图',len(ref))
t0=time.time(); cand=[]; n=0; missing=0
for (rid,fn),qids in ref.items():
    p=os.path.join(ROOT,'data','media',str(rid),fn)
    if not os.path.exists(p): p=os.path.join(ROOT,'data','media',fn)
    if not os.path.exists(p): missing+=1; continue
    try:
        im=Image.open(p); w,h=im.size; n+=1
    except Exception: continue
    r=w/max(h,1)
    # 近方形 800-1100 见方
    if 0.85<=r<=1.15 and 800<=w<=1100 and 800<=h<=1100:
        cand.append((rid,fn,w,h,qids))
print('解码',n,'缺失',missing,'近方形大边长候选',len(cand),'用时%.0fs'%(time.time()-t0))
for x in cand[:30]: print(x)
