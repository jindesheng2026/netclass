# -*- coding: utf-8 -*-
"""DB 被引用集体积预筛：排除9卷，小图(15-140KB)落盘供尺寸桶 NCC"""
import os, io, sys, sqlite3, re, json, collections, csv, time
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
MEDIA=r'E:\jin\netclass\data\media'
DB=r'E:\jin\netclass\data\app.db'
COVERED={'18331','18344','18347','18349','18880','19806','19807','19808','19809'}
IMG=re.compile(r'【IMG:([^】]+)】')
c=sqlite3.connect(r'file:%s?mode=ro'%DB,uri=True)
refs=set(); t0=time.time()
for rid,images,stem,opts,anl in c.execute("SELECT resource_id,images,stem,options,analysis FROM questions"):
    rid=str(rid)
    try:
        for x in (json.loads(images or '[]') or []): refs.add((rid,str(x)))
    except Exception: pass
    for f in IMG.findall(stem or '')+IMG.findall(opts or '')+IMG.findall(anl or ''): refs.add((rid,f))
print('被引用文件',len(refs),'收集%.0fs'%(time.time()-t0))
cand=[]; miss=0; size_stat=collections.Counter()
for rid,fn in refs:
    if rid in COVERED: continue
    p=os.path.join(MEDIA,rid,fn)
    if not os.path.exists(p): miss+=1; continue
    try: s=os.path.getsize(p)
    except OSError: miss+=1; continue
    if 15000<=s<=140000: cand.append((rid,fn,s))
print('存在',len(refs)-miss,'体积预筛候选',len(cand))
with open(r'E:\jin\netclass\data\export\_d508w_DB引用小图候选.csv','w',newline='',encoding='utf-8-sig') as fp:
    w=csv.writer(fp); w.writerow(['rid','file','bytes'])
    for r in sorted(cand): w.writerow(r)
print('候选清单已落盘')
