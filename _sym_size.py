# -*- coding: utf-8 -*-
import sys, re, os, hashlib, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
from PIL import Image
MED=r'E:\jin\netclass\data\media'
IMG=re.compile(r'【IMG:([^】]+)】')
NUM=re.compile(r'^p(\d+)_\d+\.(png|jpg|gif)$', re.I)
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select resource_id,stem from questions where pickable=1 and stem like '%【IMG:%'").fetchall()
names={}
for rid,st in rows:
    for n in IMG.findall(st or ''):
        m=NUM.match(n)
        if m and n not in names: names[n]=int(m.group(1))
print('纯序号唯一名',len(names))
tiny=0; miss=0; clusters=collections.Counter(); sample={}
sizes=collections.Counter()
for n,rid in names.items():
    p=os.path.join(MED,str(rid),n)
    try:
        with Image.open(p) as im:
            w,h=im.size
    except Exception:
        miss+=1; continue
    if w<=60 and h<=45 and 0.3<=(w/max(1,h))<=3.5:
        tiny+=1
        try:
            b=open(p,'rb').read()
            k=hashlib.md5(b).hexdigest()[:10]
        except Exception:
            continue
        clusters[k]+=1
        sample.setdefault(k,(n,w,h))
print('tiny 小图',tiny,'缺失',miss,'唯一像素簇',len(clusters))
top=clusters.most_common(40)
print('Top40 簇覆盖',sum(c for _,c in top),'条')
for k,c in top[:15]:
    n,w,h=sample[k]; print(k,c,'%sx%s'%(w,h),n)
