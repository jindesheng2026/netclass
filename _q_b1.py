# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,analysis from questions where pickable=1 and (analysis glob '*（﹣1）[0-9]*' or analysis glob '*（-1）[0-9]*') limit 240").fetchall()
    print('总数',len(rows))
    seen=0
    for qid,a in rows:
        for m in re.finditer(u'（[﹣-]1）[0-9]+', a):
            print(qid,'|',a[max(0,m.start()-30):m.end()+12].replace('\n',' '))
            seen+=1
            break
        if seen>=12: break
