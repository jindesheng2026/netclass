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
WORDS=['考四大','找帅曹','曹老师','教思考','传方法','提分快']
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
leak=[]; guard_ok=0; total=0
for qid,files in sorted(ref.items()):
    q=c.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
    if not q: continue
    g=c.execute('SELECT count(*) FROM golden_truth WHERE qid=?',(qid,)).fetchone()[0]
    a=c.execute('SELECT count(*) FROM answers WHERE question_id=?',(qid,)).fetchone()[0]
    m=c.execute('SELECT count(*) FROM manual_block WHERE qid=?',(qid,)).fetchone()[0]
    drop=set(files)
    if g+a+m>0 or qid in EX:
        guard_ok+=1
        # 护栏题应原样保留广告
        if any(x in (q['images'] or '') for x in drop): print('护栏',qid,'原样保留(符合预期)')
        continue
    total+=1
    imgs=re.findall(r'[^\s"\[\],]+\.png',q['images'] or '')
    for d in drop:
        if d in imgs: leak.append((qid,'images',d))
        for fld in ('stem','options','analysis'):
            if d in (q[fld] or ''): leak.append((qid,fld,d))
    for fld in ('stem','options','analysis'):
        for w in WORDS:
            if w in re.sub(r'\s+','',q[fld] or ''): leak.append((qid,fld,'词:'+w))
print('处置题',total,'护栏',guard_ok,'残留问题',len(leak))
for x in leak: print(x)
# 标坏题
bad=[r['id'] for r in c.execute("SELECT id FROM questions WHERE opts_bad=1 AND txt_reason LIKE 'D508W%'")]
print('本次标 opts_bad:',bad)
c.close()
