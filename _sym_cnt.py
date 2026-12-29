# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
IMG=re.compile(r'【IMG:([^】]+)】')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,stem from questions where pickable=1 and stem like '%【IMG:%'").fetchall()
print('池内题干含【IMG】的题',len(rows))
tot=0
for qid,rid,st in rows: tot+=len(IMG.findall(st or ''))
print('题干内图引用总数',tot,'平均',round(tot/max(1,len(rows)),2))
