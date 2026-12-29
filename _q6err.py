# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
IDS=[2130766,2213010,2130345,1878737,2255742,2102733]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in IDS:
        r=c.execute("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.pickable,r.name,r.subject,r.grade,r.ext from questions q join resources r on r.id=q.resource_id where q.id=?",[qid]).fetchone()
        if not r:
            print('#%d 不存在'%qid); continue
        print('='*100)
        print('#%d rid%d seq%s %s | %s %s %s | pk=%s'%(r[0],r[1],r[2],r[3],r[10],r[11],r[12],r[8]))
        print('卷名:',r[9])
        print('题干[%d]:'%len(r[4] or ''), (r[4] or '')[:300].replace(chr(10),'~'))
        print('选项[%d]:'%len(r[5] or ''), (r[5] or '')[:200].replace(chr(10),'~'))
        print('答案[%d]:'%len(r[6] or ''), (r[6] or '')[:200].replace(chr(10),'~'))
        print('解析[%d]:'%len(r[7] or ''), (r[7] or '')[:400].replace(chr(10),'~'))
