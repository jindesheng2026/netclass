# -*- coding: utf-8 -*-
import os,sys,sqlite3,re,json,collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
MEDIA=os.path.join(ROOT,'data','media')
# basename -> 所在rid目录
idx=collections.defaultdict(list)
for rid in os.listdir(MEDIA):
    d=os.path.join(MEDIA,rid)
    if not os.path.isdir(d): continue
    for fn in os.listdir(d):
        idx[fn].append(rid)
print('media 文件名总数:',len(idx))
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("SELECT id,resource_id,stem,options,analysis,images FROM questions WHERE pickable=1").fetchall()
exist_elsewhere=0; truly_gone=0; gone_list=[]
for r in rows:
    try: imgs=set(json.loads(r['images'] or '[]'))
    except: imgs=set()
    miss=set()
    for v in (r['stem'],r['options'],r['analysis']):
        for fn in re.findall(r'【IMG:([^】]+)】',v or ''):
            if fn not in imgs: miss.add(fn)
    for fn in miss:
        if fn in idx:
            exist_elsewhere+=1
        else:
            truly_gone+=1
            gone_list.append((r['id'],r['resource_id'],fn))
print('悬空图 存在于其他rid:',exist_elsewhere,' 全库确实不存在:',truly_gone)
# 存在于其他rid的样例
db.close()
