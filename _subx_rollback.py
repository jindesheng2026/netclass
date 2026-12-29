# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select rowid,id from _subx_bak where rowid>116").fetchall()
    print('待回滚',len(rows))
    ids=[r[1] for r in rows]
    for qid in ids:
        full=c.execute("select * from _subx_bak where rowid=(select min(rowid) from _subx_bak where rowid>116 and id=?)",[qid]).fetchone()
        cols=[d[0] for d in c.execute('select * from questions limit 1').description]
        # 用整行写回
        q="update questions set " + ",".join("%s=?"%k for k in cols if k!='id') + " where id=?"
        vals=[full[cols.index(k)] for k in cols if k!='id']+[qid]
        c.execute(q,vals)
    c.commit()
    print('回滚完成')
    print('1254487:',c.execute('select options from questions where id=1254487').fetchone()[0])
    print('1768069:',c.execute('select options from questions where id=1768069').fetchone()[0][:100])
