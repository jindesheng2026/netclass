# -*- coding: utf-8 -*-
import os,sys,sqlite3,re,collections,csv
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
CSV=r'E:\jin\netclass\data\export\_d508w_曹老师_md5命中.csv'
ref=collections.defaultdict(list)
with open(CSV,encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        if r['qids']:
            for q in r['qids'].split(';'): ref[int(q)].append(r['file'])
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
for qid in (1286200,2168712,2143334,2223894,2143491,2109703):
    q=c.execute('SELECT id,options,stem,images FROM questions WHERE id=?',(qid,)).fetchone()
    drop=set(ref[qid])
    print('='*60)
    print(qid,'drop',drop)
    print('  STEM:',re.sub(r'\s+',' ',q['stem'] or '')[:80])
    print('  OPTS:',q['options'])
c.close()
