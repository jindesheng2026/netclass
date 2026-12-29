# -*- coding: utf-8 -*-
import os,sys,sqlite3,re,collections,csv
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
CSV=r'E:\jin\netclass\data\export\_d508w_曹老师_md5命中.csv'
allf={}; used=set()
with open(CSV,encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        allf[r['file']]=(r['rid'],r['cluster'])
        if r['qids']:
            for q in r['qids'].split(';'): used.add(r['file'])
c=sqlite3.connect(config.DB_PATH)
# 全库引用文件名集合
ref=set()
for (imgs,) in c.execute("SELECT images FROM questions WHERE images IS NOT NULL AND images<>''"):
    for fn in re.findall(r'[^\s"\[\],]+\.png',imgs or ''): ref.add(fn)
orphan=[(f,allf[f]) for f in allf if f not in ref]
print('md5命中文件',len(allf),'被引用',len(used),'孤儿未引用',len(orphan))
oc=collections.Counter(x[1][1] for x in orphan)
print('孤儿分簇',dict(oc))
# 物理存在的孤儿
exist=[(f,rid) for f,(rid,cl) in orphan if os.path.exists(os.path.join(ROOT,'data','media',rid,f))]
print('磁盘存在孤儿',len(exist))
c.close()
