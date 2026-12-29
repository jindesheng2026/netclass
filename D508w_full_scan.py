# -*- coding: utf-8 -*-
import os,sqlite3,re,json,sys
from PIL import Image
import numpy as np
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
MED=os.path.join(ROOT,'data','media')
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
rows=c.execute("SELECT id,resource_id,images FROM questions WHERE images IS NOT NULL AND images<>''").fetchall()
# 收集引用图: rid -> set(文件名)
ref={}
for r in rows:
    for fn in re.findall(r'([^\s"\[\],]+?\.png)',r['images'] or ''):
        ref.setdefault(r['resource_id'],{}).setdefault(fn,[]).append(r['id'])
print('引用图 rid 卷数',len(ref))
banner=[]; qr=[]
scanned=0
for rid,fs in ref.items():
    for fn,qids in fs.items():
        # 文件名形如 p<rid>_xxx.png 或 g<rid>_xxx.png
        m=re.match(r'[pg]?(\d+)_',fn)
        p=os.path.join(MED,str(rid),fn)
        if not os.path.exists(p):
            p=os.path.join(MED,fn)
        if not os.path.exists(p): continue
        try:
            im=Image.open(p).convert('RGB'); w,h=im.size; a=np.array(im); scanned+=1
            blue=((a[:,:,2]>120)&(a[:,:,0]<100)&(a[:,:,1]<150)).mean()
            dark=(a.mean(axis=2)<120).mean()
            ratio=w/h
            if ratio>2.2 and blue>0.05:
                banner.append((rid,fn,qids,w,h,round(float(blue),3),round(ratio,2)))
            elif 0.85<ratio<1.18 and 0.30<dark<0.55 and w>150:
                qr.append((rid,fn,qids,w,h,round(float(dark),3)))
        except Exception as e:
            pass
print('扫描图',scanned)
print('=== 横幅广告候选',len(banner),'===')
for x in sorted(banner): print(x)
print('=== 二维码/人像候选',len(qr),'===')
for x in sorted(qr)[:60]: print(x)
c.close()
