# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, random, collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config, app
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rids=[r['resource_id'] for r in db.execute("SELECT DISTINCT resource_id FROM questions WHERE pickable=1 AND images<>'[]'")]
random.seed(11); sample=random.sample(rids,60)
d613=0; geo=0; geo_list=[]
for rid in sample:
    rows=db.execute("SELECT images FROM questions WHERE resource_id=?",(rid,)).fetchall()
    names=set()
    for r in rows:
        try:
            for n in json.loads(r['images']): names.add(n)
        except: pass
    for n in names:
        pw,ph=app._img_px(rid,n)
        if not pw or not ph: continue
        if app._wmf_size(rid,n): continue
        asp=ph/pw
        if ph<=350 and (ph<=120 or pw/ph>=3.0):
            col=app._img_color(rid,n)
            if col<0.05:
                d613+=1
                # 近方几何线稿
                if pw>=150 and 50<=ph<=130 and 0.30<=asp<=1.05:
                    geo+=1
                    if len(geo_list)<15: geo_list.append((rid,n,pw,ph,round(asp,2),round(col,3)))
print('抽样 D613 单色小图',d613,'其中近方几何疑似',geo)
for x in geo_list: print(x)
db.close()
