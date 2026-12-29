# -*- coding: utf-8 -*-
"""D255 回滚：_qedge_bak → 回写 stem/pickable/txt_bad。用法：python _qedge_rb.py [all|qid,qid]"""
import sys
sys.path.insert(0, r'E:\jin\netclass')
import db

ARG = sys.argv[1] if len(sys.argv) > 1 else 'all'
with db.db() as c:
    n = c.execute('select count(*) from _qedge_bak').fetchone()[0]
    print('_qedge_bak %d 行' % n)
    if ARG == 'all':
        rows = c.execute('select qid,stem,pickable,txt_bad from _qedge_bak').fetchall()
    else:
        ids = [int(x) for x in ARG.split(',')]
        rows = c.execute('select qid,stem,pickable,txt_bad from _qedge_bak where qid in (%s)'
                         % ','.join('?' * len(ids)), ids).fetchall()
    for qid, stem, pick, bad in rows:
        c.execute('update questions set stem=?, pickable=?, txt_bad=? where id=?', (stem, pick, bad, qid))
    c.commit()
    print('回写 %d 条；池内 %d' % (len(rows), c.execute('select count(*) from questions where pickable=1').fetchone()[0]))
