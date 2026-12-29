# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    dup=[]
    for qid,anl in c.execute("select id,analysis from questions where pickable=1 and analysis like '%'||char(10)||'%'").fetchall():
        ls=[x.strip() for x in (anl or '').split('\n') if x.strip()]
        if len(ls)>=2 and ls[-1]==ls[-2]: dup.append((qid,ls))
    print('共',len(dup))
    for qid,ls in dup[:6]:
        print('==',qid,'尾行 len',len(ls[-1]))
        print('   倒数2:',ls[-2][:90])
        print('   最后  :',ls[-1][:90])
    from collections import Counter
    print(Counter(min(len(ls[-1]),200) for _,ls in dup).most_common(6))
