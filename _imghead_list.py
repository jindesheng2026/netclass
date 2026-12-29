# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
def clean(s): return re.sub(u'[\ud800-\udfff]','',s or '')
out=[]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    fl=c.execute("select qid,rid,detail from quality_flags where flag='img_head_unfixed' and source='gate_imghead'").fetchall()
    print('打标条数',len(fl),'唯一题',len(set(x[0] for x in fl)))
    names={}
    for qid,rid,d in fl:
        if rid not in names:
            nm=c.execute("select name from resources where id=?",[rid]).fetchone()
            names[rid]=nm[0] if nm else ''
        seq=c.execute("select seq from questions where id=?",[qid]).fetchone()
        out.append([qid,rid,seq[0] if seq else '',clean(names[rid]),clean(d or '')])
p=r'E:\jin\netclass\data\export\IMG标记未修_打标清单_20261214.csv'
with open(p,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['qid','rid','seq','卷名','原因']); w.writerows(out)
print('台账',p,len(out))
