# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
from collections import Counter
RX=re.compile(u'(\\d+\\.\\d+)\\s*×\\s*10\\s*([0-9]{1,2})(?!\\d)')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=[]
    for qid,st in c.execute("select id,stem from questions where pickable=1 and stem is not null"):
        for m in RX.finditer(st):
            i=m.start()
            rows.append((qid,m.group(0),m.group(2),st[max(0,i-25):i+len(m.group(0))+25].replace(chr(10),'~')))
    print('严判据 底数带小数点+指数1~2位',len(rows),'处',len(set(x[0] for x in rows)),'题')
    print('指数分布:',Counter(x[2] for x in rows).most_common(12))
    for r in rows[:10]:
        print('  ',r[0],'|',r[3])
    print()
    print('=== 答案已有上标的题（回验锚点）===')
    n=0
    for qid,st,an in c.execute("select id,stem,answer from questions where pickable=1"):
        if not an or not st: continue
        if re.search(u'×10[⁰¹²³⁴⁵⁶⁷⁸⁹]', an) and RX.search(st):
            print('  #',qid,'ans=',repr(an[:35]),'| stem=',st[:55].replace(chr(10),'~'))
            n+=1
        if n>=8: break
