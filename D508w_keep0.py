# -*- coding: utf-8 -*-
import os,sys,sqlite3,re,csv,collections
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
csv_p=r'E:\jin\netclass\data\export\_d508w_曹老师_md5命中.csv'
qmap=collections.defaultdict(list)
with open(csv_p,encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        if r['qids']:
            for q in r['qids'].split(';'): qmap[int(q)].append(r['file'])
for q in sorted(qmap):
    qr=c.execute('SELECT id,resource_id,stem,answer,analysis,images FROM questions WHERE id=?',(q,)).fetchone()
    if not qr: continue
    ads=set(qmap[q]); imgs=re.findall(r'[^\s"\[\],]+\.png',qr['images'] or '')
    keep=[x for x in imgs if x not in ads]
    if keep: continue  # 只看保留0
    stem=re.sub(r'\s+',' ',qr['stem'] or '')[:140]
    print(q,'rid',qr['resource_id'],'| ans:',(qr['answer'] or '')[:30],'| stem:',stem)
c.close()
