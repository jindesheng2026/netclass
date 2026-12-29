# -*- coding: utf-8 -*-
import os,sys,sqlite3,csv
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
CSV=r'E:\jin\netclass\data\export\_d508w_曹老师_md5命中.csv'
pairs=set()
with open(CSV,encoding='utf-8-sig') as f:
    for r in csv.DictReader(f): pairs.add((r['rid'],r['file']))
ids=[1291424,1291622,1291644,2109591,2109699,2109703,2109705,2143491,2167192,2168705,2168708,2168710,2168725,2168727,2223894,2223895,2223902,2223911]
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
for qid in ids:
    q=c.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis,images FROM questions WHERE id=?",(qid,)).fetchone()
    if not q: print(qid,'不在库'); continue
    rid=str(q['resource_id'])
    ads=[fn for (rr,fn) in pairs if rr==rid and fn in (' '.join([q['stem'] or '',q['options'] or '',q['analysis'] or '',q['images'] or '']))]
    print('='*72)
    print(qid,'rid',rid,'qtype',q['qtype'],'ads',ads)
    print(' STEM:',(q['stem'] or '')[:120])
    print(' OPTS:',(q['options'] or '')[:120])
    print(' IMGS:',(q['images'] or '')[:160])
c.close()
