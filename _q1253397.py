# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    r=c.execute('select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,q.pickable,r.name,r.subject,r.grade,r.ext from questions q join resources r on r.id=q.resource_id where q.id=1253397').fetchone()
print('qid=%s rid=%s seq=%s %s | %s | %s %s %s pk=%s'%(r[0],r[1],r[2],r[3],r[10],r[11],r[12],r[13],r[9]))
for k,v in (('题干',r[4]),('选项',r[5]),('答案',r[6]),('解析',r[7]),('图',r[8])):
    print('['+k+']'); print(v)
