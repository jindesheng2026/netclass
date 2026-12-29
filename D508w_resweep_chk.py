# -*- coding: utf-8 -*-
import os,sys,sqlite3,csv,hashlib,collections
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
CSV=r'E:\jin\netclass\data\export\_d508w_曹老师_md5命中.csv'
rows=list(csv.DictReader(open(CSV,encoding='utf-8-sig')))
pairs={(r['rid'],r['file']):(r['cluster'],r['md5'],r['bytes']) for r in rows}
REF={'band':'8e985e79c7753a8ffdf80f39cf97cf1b','qr':'02da81f67b3e9ab2e44a02892b1053b2'}
# 12 处置题
ids=[1291424,1291622,1291644,2109591,2109703,2143491,2167192,2168705,2223894,2223895,2223902,2223911]
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
for qid in ids:
    q=c.execute('SELECT id,resource_id,stem,options,analysis,images FROM questions WHERE id=?',(qid,)).fetchone()
    rid=str(q['resource_id']); blob=' '.join([q['stem'] or '',q['options'] or '',q['analysis'] or '',q['images'] or ''])
    drops=sorted({fn for fn in {r['file'] for r in rows} if fn in blob and (rid,fn) in pairs})
    print('='*66,qid,'rid',rid)
    for fn in drops:
        cl,csvmd5,csvbytes=pairs[(rid,fn)]
        p=os.path.join(ROOT,'data','media',rid,fn)
        if os.path.exists(p):
            b=open(p,'rb').read(); md5=hashlib.md5(b).hexdigest(); by=len(b)
            ok='真广告' if md5==REF[cl] else '变体MD5不符'
        else:
            md5='已归档'; by='-'; ok='已归档(按CSV)'
        print(f'  [{cl}] {fn} 字节{by} csvmd5={csvmd5[:8]} 实={str(md5)[:8]} {ok}')
c.close()
