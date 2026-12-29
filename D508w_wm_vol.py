# -*- coding: utf-8 -*-
import os,sys,sqlite3,re,collections,csv,time
from PIL import Image
import numpy as np
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
Image.MAX_IMAGE_PIXELS=None
CSV=r'E:\jin\netclass\data\export\_d508w_曹老师_md5命中.csv'
rids=set()
with open(CSV,encoding='utf-8-sig') as f:
    for r in csv.DictReader(f): rids.add(r['rid'])
print('广告卷',len(rids))
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
ref=collections.defaultdict(list)
for r in c.execute("SELECT id,resource_id,images FROM questions WHERE images IS NOT NULL AND images<>''"):
    if str(r['resource_id']) in rids:
        for fn in re.findall(r'[^\s"\[\],]+\.png',r['images'] or ''):
            ref[(str(r['resource_id']),fn)].append(r['id'])
c.close()
print('这些卷被引用图',len(ref))
t0=time.time(); cand=[]
for (rid,fn),qids in ref.items():
    p=os.path.join(ROOT,'data','media',rid,fn)
    if not os.path.exists(p): continue
    try:
        im=Image.open(p).convert('RGB'); w,h=im.size; a=np.array(im)
    except Exception: continue
    r=w/max(h,1)
    dark=(a.mean(axis=2)<120).mean()
    blue=((a[:,:,2]>120)&(a[:,:,0]<100)&(a[:,:,1]<150)).mean()
    if 0.85<=r<=1.15 and 800<=w<=1100 and dark<0.04:
        cand.append((rid,fn,w,h,round(float(dark),3),round(float(blue),3),qids))
print('近方形淡墨候选',len(cand),'用时%.0fs'%(time.time()-t0))
for x in cand: print(x)
