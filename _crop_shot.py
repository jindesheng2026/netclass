# -*- coding: utf-8 -*-
u"""为指定题生成裁剪图（目视验收用）"""
import sqlite3, sys, os, re
sys.stdout.reconfigure(encoding='utf-8')
import review_kit as rk

c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
for qid in [int(x) for x in sys.argv[1:]]:
    q = c.execute('SELECT id,resource_id,seq,src_seq,stem,qtype FROM questions WHERE id=?', (qid,)).fetchone()
    if not q:
        print('q%s 不存在' % qid); continue
    fn = '%d_q%d.png' % (q['resource_id'], qid)
    p = os.path.join(rk.CACHE, fn)
    if os.path.exists(p):
        os.remove(p)
    box = rk.locate_box(dict(q))
    got = rk.render_crop(q['resource_id'], dict(q))
    print('q=%s rid=%s page=%s how=%s -> %s' % (qid, q['resource_id'], (box or {}).get('page'),
                                              (box or {}).get('how'), got))
    if got:
        print('   %s' % os.path.join(rk.CACHE, got))
