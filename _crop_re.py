# -*- coding: utf-8 -*-
u"""重生成 6 个试点题的裁剪图（清缓存后），用于目视验收"""
import sqlite3, sys, os, re
sys.stdout.reconfigure(encoding='utf-8')
import review_kit as rk

c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
qids = [412, 429, 483, 551, 2142, 2152]
for qid in qids:
    q = c.execute('SELECT id,resource_id,seq,src_seq,stem,qtype FROM questions WHERE id=?', (qid,)).fetchone()
    if not q:
        print('q%s 不存在' % qid); continue
    pid = q['resource_id']
    fn = '%d_q%d.png' % (pid, qid)
    p = os.path.join(rk.CACHE, fn)
    if os.path.exists(p):
        os.remove(p)
    b = rk.locate_box(dict(q))
    got = rk.render_crop(pid, dict(q))
    print('q=%s rid=%s page=%s rect=%s how=%s -> %s %s' %
          (qid, pid, (b or {}).get('page'), tuple(round(x) for x in (b or {}).get('rect', ())),
           (b or {}).get('how'), got,
           (os.path.getsize(os.path.join(rk.CACHE, got)) if got else 0)))
