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
EX={1203066,1202862,1048129,143400,807060}
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
fields={'stem':0,'options':0,'analysis':0}
opt_ex=collections.Counter()
for qid,files in ref.items():
    q=c.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
    if not q: continue
    g=c.execute('SELECT count(*) FROM golden_truth WHERE qid=?',(qid,)).fetchone()[0]
    a=c.execute('SELECT count(*) FROM answers WHERE question_id=?',(qid,)).fetchone()[0]
    m=c.execute('SELECT count(*) FROM manual_block WHERE qid=?',(qid,)).fetchone()[0]
    if g+a+m>0 or qid in EX: continue
    drop=set(files)
    for fld in ('stem','options','analysis'):
        t=q[fld] or ''
        for d in drop:
            if d in t: fields[fld]+=1
    if q['options'] and any(d in (q['options'] or '') for d in drop): opt_ex[qid]+=1
print('广告占位出现字段次数:',fields)
print('options 含广告的题:',dict(opt_ex))
c.close()
