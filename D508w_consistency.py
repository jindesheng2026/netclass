# -*- coding: utf-8 -*-
import os,sys,sqlite3,re,collections,csv,json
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
bad=[]
for qid,files in sorted(ref.items()):
    q=c.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
    if not q: continue
    g=c.execute('SELECT count(*) FROM golden_truth WHERE qid=?',(qid,)).fetchone()[0]
    a=c.execute('SELECT count(*) FROM answers WHERE question_id=?',(qid,)).fetchone()[0]
    m=c.execute('SELECT count(*) FROM manual_block WHERE qid=?',(qid,)).fetchone()[0]
    if g+a+m>0 or qid in EX: continue
    drop=set(files)
    imgs=re.findall(r'[^\s"\[\],]+\.png',q['images'] or '')
    # 文本中出现广告文件名?
    for fld in ('stem','options','analysis'):
        t=q[fld] or ''
        for d in drop:
            if d in t: bad.append((qid,fld,'残留广告文件',d))
        for w in WORDS:
            if w in re.sub(r'\s+','',t): bad.append((qid,fld,'残文词',w))
    # images 里广告文件未清(脚本将清,此处查现状)
    leak=[x for x in imgs if x in drop]
    if leak: bad.append((qid,'images','images 仍含广告',leak))
print('待处置题',len(ref)-6,'问题项',len(bad))
for b in bad: print(b)
c.close()
