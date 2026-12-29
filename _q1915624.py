import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    r=c.execute('select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,q.pickable,q.txt_bad,r.name,r.grade,r.path from questions q join resources r on r.id=q.resource_id where q.id=?',[1915624]).fetchone()
    if not r: print('不存在')
    else:
        print('qid=%s rid=%s seq=%s %s | %s %s'%(r[0],r[1],r[2],r[3],r[11],r[12]))
        print('卷:',r[13]); print('pickable=%s txt_bad=%s'%(r[9],r[10]))
        print('[题干]',r[4] or '')
        print('[选项]',(r[5] or '')[:300])
        print('[答案]',r[6] or '')
        print('[解析]',(r[7] or '')[:600])
        print('[图]',(r[8] or '')[:200])
