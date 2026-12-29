# -*- coding: utf-8 -*-
import os,sys,csv,sqlite3,re,collections,json
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
csv_p=r'E:\jin\netclass\data\export\_d508w_曹老师_md5命中.csv'
qids=set(); rows=[]
with open(csv_p,encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        qs=r['qids']
        if qs:
            for q in qs.split(';'): qids.add(int(q))
        rows.append(r)
print('被引用文件',len([x for x in rows if x['qids']]),'去重题',len(qids))
# 护栏
gt=set(x[0] for x in c.execute('SELECT qid FROM golden_truth'))
mb=set(x[0] for x in c.execute('SELECT qid FROM manual_block'))
ans=set(x[0] for x in c.execute('SELECT question_id FROM answers'))
EX={1203066,1202862,1048129,143400,807060}
guard={}
for q in sorted(qids):
    g='GT' if q in gt else ''
    m='MB' if q in mb else ''
    a='ANS' if q in ans else ''
    e='EX' if q in EX else ''
    flag=','.join(x for x in (g,m,a,e) if x)
    if flag: guard[q]=flag
print('护栏命中:',guard)
# 每题现状
qmap=collections.defaultdict(list)
for r in rows:
    if r['qids']:
        for q in r['qids'].split(';'):
            qmap[int(q)].append((r['cluster'],r['file']))
print('=== 每题引用图 ===')
for q in sorted(qmap):
    qr=c.execute('SELECT id,resource_id,qtype,images,pickable,has_answer FROM questions WHERE id=?',(q,)).fetchone()
    if not qr: print(q,'不在库'); continue
    imgs=re.findall(r'[^\s"\[\],]+\.png',qr['images'] or '')
    ads=[f for cl,f in qmap[q]]
    keep=[f for f in imgs if f not in ads]
    print(q,'rid',qr['resource_id'],'pick',qr['pickable'],'ha',qr['has_answer'],'| 广告',len(ads),'保留',len(keep))
