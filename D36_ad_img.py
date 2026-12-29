# -*- coding: utf-8 -*-
import os,sqlite3,re,sys
from PIL import Image
import numpy as np
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
MED=os.path.join(ROOT,'data','media')
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
rows=c.execute("SELECT id,images FROM questions WHERE resource_id=27548").fetchall()
ref={}
for r in rows:
    for m in re.findall(r'p27548_([^\]"]+)',r['images'] or ''):
        ref.setdefault(m,[]).append(r['id'])
print('被引用图数',len(ref))
ad=[]
for fn,qids in ref.items():
    p=os.path.join(MED,'27548',f'p27548_{fn}')
    if not os.path.exists(p): continue
    im=Image.open(p).convert('RGB'); w,h=im.size
    a=np.array(im)
    # 蓝色像素: B高 R低
    blue=((a[:,:,2]>120)&(a[:,:,0]<100)&(a[:,:,1]<150)).mean()
    ratio=w/h
    if ratio>2.2 and blue>0.05:
        ad.append((fn,qids,w,h,round(blue,3),round(ratio,2)))
print('广告横幅候选(宽幅+蓝字):',len(ad))
for x in sorted(ad): print(x)
c.close()
