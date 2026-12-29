# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
from collections import Counter
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    bs=[]; vc=[]
    for qid,st,anl in c.execute("select id,stem,analysis from questions where pickable=1"):
        for f in (st,anl):
            if not f: continue
            if '\\' in f:
                for m in re.finditer(r'\\(.{0,3})', f):
                    bs.append((qid,m.group(1)))
        if st and re.search(u'(?<![△▲])V[A-Z]{2}', st):
            for m in re.finditer(u'(?<![△▲])V[A-Z]{2}', st):
                vc.append((qid,m.group(0)))
    print('反斜杠出现',len(bs),'题',len(set(x[0] for x in bs)))
    print('  后接形态 top15:',[(k,v) for k,v in Counter(x[1] for x in bs).most_common(15)])
    print('V+2字母',len(vc),'题',len(set(x[0] for x in vc)))
    print('  形态 top15:',[(k,v) for k,v in Counter(x[1] for x in vc).most_common(15)])
    with open(r'E:\jin\netclass\data\export\反斜杠乱杠_候选_20261214.csv','w',newline='',encoding='utf-8-sig') as f:
        wr=csv.writer(f); wr.writerow(['题号','反斜杠后接']); wr.writerows(sorted(bs,key=lambda x:x[0])[:4000])
    with open(r'E:\jin\netclass\data\export\V加2字母_候选_20261214.csv','w',newline='',encoding='utf-8-sig') as f:
        wr=csv.writer(f); wr.writerow(['题号','片段']); wr.writerows(sorted(vc,key=lambda x:x[0]))
