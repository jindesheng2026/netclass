# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,stem from questions where pickable=1 and stem like '%^%' limit 300").fetchall()
    for qid,s in rows[:10]:
        m=re.search(r'.{0,25}\^.{0,25}', s or '')
        print(qid, m.group() if m else '')
