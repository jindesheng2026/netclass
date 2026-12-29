# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,stem from questions where pickable=1 and stem like '%|%ⁿ%|%'").fetchall()
    for qid,s in rows:
        i=s.find('ⁿ')
        print(qid,'|',s[max(0,i-45):i+25].replace('\n',' '))
    print('=== 分析里 （﹣1）N 丢上标 ===')
    print(c.execute("select count(*) from questions where pickable=1 and analysis glob '*（﹣1）[0-9]*'").fetchone()[0])
    print(c.execute("select count(*) from questions where pickable=1 and analysis glob '*（-1）[0-9]*'").fetchone()[0])
