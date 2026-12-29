# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=600000')
    r=c.execute('select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,q.pickable,q.txt_bad,r.name,r.subject,r.grade,r.ext,r.path from questions q join resources r on r.id=q.resource_id where q.id=1887987').fetchone()
print('qid=%s rid=%s seq=%s %s | %s | %s %s %s pk=%s txt_bad=%s'%(r[0],r[1],r[2],r[3],r[11],r[12],r[13],r[14],r[9],r[10]))
print('path:',r[15])
print('[题干]',repr(r[4]))
print('[选项]',repr(r[5]))
print('[答案]',repr(r[6]))
print('[解析]',repr((r[7] or '')[:400]))
print('[图]',(r[8] or '')[:200])
