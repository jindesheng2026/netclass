# -*- coding: utf-8 -*-
import sys, json, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print('opts_bad 分布',c.execute("select opts_bad,count(*) from questions group by opts_bad").fetchall())
    n=0; pool=0; byq=collections.Counter(); samples=[]
    for qid,pk,qt,op in c.execute("select id,pickable,qtype,options from questions where qtype='choice'"):
        try: o=json.loads(op or '[]')
        except: continue
        if not isinstance(o,list): continue
        if any((not (x or '').strip()) for x in o):
            n+=1
            if pk==1:
                pool+=1
                byq[qt]+=1
                if len(samples)<12: samples.append((qid,o))
print('含空项选择题 全库',n,' 池内',pool)
print('--- 池内抽样 ---')
for x in samples: print(' q%d %s'%(x[0],str(x[1])[:110]))
