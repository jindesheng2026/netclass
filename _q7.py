# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
IDs=[1263507,1255392,1700566,1685630,1682003,1713928,1920473]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=600000')
    for qid in IDs:
        r=c.execute('select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,q.pickable,q.txt_bad,r.name,r.subject,r.grade,r.ext from questions q join resources r on r.id=q.resource_id where q.id=?',[qid]).fetchone()
        if not r: print('qid',qid,'不存在'); continue
        print('='*80)
        print('qid=%s rid=%s seq=%s %s | %s | %s %s %s | pk=%s txt_bad=%s'%(r[0],r[1],r[2],r[3],r[11],r[12],r[13],r[14],r[9],r[10]))
        print('[题干]',repr(r[4]))
        print('[选项]',repr((r[5] or '')[:300]))
        print('[答案]',repr((r[6] or '')[:200]))
        print('[解析]',repr((r[7] or '')[:300]))
        print('[图]',(r[8] or '')[:200])
