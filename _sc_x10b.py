# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
from collections import Counter
RX=re.compile(u'(\\d+\\.\\d+)\\s*×\\s*10\\s*([0-9]{1,2})(?!\\d)')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=[]
    for qid,st,an,anl in c.execute("select id,stem,answer,analysis from questions where pickable=1 and stem is not null"):
        for m in RX.finditer(st):
            i=m.start(); b=m.group(2)
            rows.append((qid,m.group(0),b,st[max(0,i-25):i+len(m.group(0))+25].replace('\n','~')))
    print('严判据（只题干/底数带小数点/指数1~2位）',len(rows),'处',len(set(x[0] for x in rows)),'题')
    print('指数分布:',Counter(x[2] for x in rows).most_common(12))
    print('样本:')
    for r in rows[:10]: print('  ',r[0],'|',r[3])
    print()
    print('=== 答案里已有上标或 e 记数的题（可做回验锚点）===')
    n=0
    for qid,st,an in c.execute("select id,stem,answer from questions where pickable=1"):
        if not an: continue
        if re.search(u'×10[⁰¹²³⁴⁵⁶⁷⁸⁹]|e[+-]?[0-9]+', an) and st and RX.search(st):
            print('  #%d ans=%s | stem=%s'%(qid,an[:30],st[:60].replace('\n','~')); n+=1
        if n>=8: break
