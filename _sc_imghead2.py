# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
from collections import Counter
OK=re.compile(u'【IMG:([^】\\n]{1,160})】')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    tot=0; ok=0; bad=[]
    for qid,st,op,an,anl in c.execute("select id,stem,options,answer,analysis from questions where pickable=1"):
        for f,lab in ((st,'stem'),(op,'options'),(an,'answer'),(anl,'analysis')):
            if not f or u'【IMG:' not in f: continue
            t=f.count(u'【IMG:'); o=len(OK.findall(f))
            tot+=t; ok+=o
            if t>o:
                # 找出坏掉的位置
                for k in range(t-o):
                    bad.append((qid,lab))
                if len(bad)<2000:
                    # 抽第一个坏位置上下文
                    pos=0; cnt=0
                    for m in re.finditer(u'【IMG:', f):
                        seg=f[m.start():m.start()+120]
                        if not OK.match(seg):
                            bad[-1]=(qid,lab,seg[:90].replace(chr(10),'~'),f[max(0,m.start()-18):m.start()].replace(chr(10),'~'))
                            break
    good=[x for x in bad if len(x)>2]
    print('【IMG: 总',tot,'| 完整',ok,'| 断头',tot-ok)
    print('断头题',len(set(x[0] for x in bad)))
    print()
    print('断头样本（题号|字段|标记后90字符|标记前18字符）:')
    for x in good[:12]:
        print('  ',x[0],x[1],'|',repr(x[2]),'||前:',repr(x[3]))
