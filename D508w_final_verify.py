# -*- coding: utf-8 -*-
import os,sys,sqlite3,re,csv,collections
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
CSV=r'E:\jin\netclass\data\export\_d508w_曹老师_md5命中.csv'
pairs=set(); cluster={}
with open(CSV,encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        pairs.add((r['rid'],r['file'])); cluster[(r['rid'],r['file'])]=r['cluster']
print('md5命中',len(pairs))
GUARD={2143278,2143314,2143349,2143514,2143534,2168704}
c=sqlite3.connect(config.DB_PATH)
res=collections.defaultdict(list)
for r in c.execute("SELECT id,resource_id,stem,options,analysis,images FROM questions"):
    qid,rid,stem,opts,ana,imgs=r; rid=str(rid)
    blob=' '.join([stem or '',opts or '',ana or '',imgs or ''])
    hit=[fn for (rr,fn) in pairs if rr==rid and fn in blob]
    if hit: res[qid].append((rid,hit))
print('DB 仍含广告题数(rid+file精确)',len(res))
g=sum(1 for q in res if q in GUARD)
print('护栏',g,'非护栏残留',len(res)-g)
for q,lst in res.items():
    rid,hit=lst[0]
    mark='GUARD' if q in GUARD else 'XXX'
    print(' ',mark,q,'rid',rid,'n',len(hit),[cluster[(rid,x)] for x in hit][:3])
c.close()
