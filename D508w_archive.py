# -*- coding: utf-8 -*-
"""D508W 曹老师广告孤儿图物理归档：md5 命中且当前 DB 零引用的文件移到 media_ads_removed（备份不删）。"""
import os,sys,sqlite3,re,csv,json,shutil,collections
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
APPLY='--apply' in sys.argv
CSV=r'E:\jin\netclass\data\export\_d508w_曹老师_md5命中.csv'
BAK=os.path.join(ROOT,'data','media_ads_removed')
# 全部命中文件
allf={}
with open(CSV,encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        allf[r['file']]=(r['rid'],r['cluster'])
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
ref=set()
for r in c.execute("SELECT images,stem,options,analysis FROM questions WHERE images IS NOT NULL AND images<>''"):
    for fn in re.findall(r'[^\s"\[\],]+\.png',(r['images'] or '')+(r['stem'] or '')+(r['options'] or '')+(r['analysis'] or '')):
        ref.add(fn)
c.close()
move=[]; still=[]
for fn,(rid,cl) in allf.items():
    p=os.path.join(ROOT,'data','media',rid,fn)
    if fn in ref:
        still.append((rid,fn)); continue
    if os.path.exists(p): move.append((rid,fn,p))
print('命中文件',len(allf),'仍被引用',len(still),'可归档',len(move))
print('归档分簇',dict(collections.Counter(x[1] and x[2] for x in [])))
if still: print('仍被引用(不归档):',still[:10])
if not APPLY:
    print('[dry-run] 未移动。--apply 归档。'); sys.exit(0)
n=0
for rid,fn,p in move:
    dst=os.path.join(BAK,rid,fn)
    os.makedirs(os.path.dirname(dst),exist_ok=True)
    shutil.move(p,dst); n+=1
print('已归档',n,'->',BAK)
