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
WORDS=['考四大','找帅曹','帅曹','曹老师','教思考','传方法','提分快','曹老','师数学']
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
hits=[]
for qid,files in sorted(ref.items()):
    q=c.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
    if not q: continue
    g=c.execute('SELECT count(*) FROM golden_truth WHERE qid=?',(qid,)).fetchone()[0]
    a=c.execute('SELECT count(*) FROM answers WHERE question_id=?',(qid,)).fetchone()[0]
    m=c.execute('SELECT count(*) FROM manual_block WHERE qid=?',(qid,)).fetchone()[0]
    if g+a+m>0 or qid in EX: continue
    for fld in ('stem','options','analysis'):
        t=q[fld] or ''
        for w in WORDS:
            if w in t:
                hits.append((qid,fld,w,re.sub(r'\s+',' ',t)[:120]))
                break
for h in hits: print(h)
print('残文命中题数',len(set(x[0] for x in hits)))
c.close()
