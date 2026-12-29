# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    r=c.execute('select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,q.pickable,r.name,r.subject,r.grade,r.ext from questions q join resources r on r.id=q.resource_id where q.id=1903752').fetchone()
print('qid=%s rid=%s seq=%s %s | %s | %s %s %s pk=%s'%(r[0],r[1],r[2],r[3],r[10],r[11],r[12],r[13],r[9]))
print('[题干]',repr(r[4]))
print('[选项]',repr(r[5]))
print('[答案]',repr(r[6]))
print('[解析]',repr(r[7]))
print('[图]',r[8])
