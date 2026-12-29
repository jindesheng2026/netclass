# -*- coding: utf-8 -*-
u"""按 _numtail_rb_bak 回滚整卷重建"""
import sqlite3, sys, json
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'data\app.db', timeout=300); c.row_factory = sqlite3.Row
COLS = ['id', 'resource_id', 'seq', 'qtype', 'stem', 'options', 'answer', 'analysis', 'points', 'score',
        'difficulty', 'images', 'has_answer', 'opts_bad', 'cond_bad', 'cond_reason', 'pickable', 'kp',
        'txt_bad', 'txt_reason', 'sub', 'src_seq', 'diff_score', 'diff_star', 'is_final']
for rid in (sys.argv[1:] or ['737035']):
    rid = int(rid)
    snap = c.execute('SELECT qid,payload FROM _numtail_rb_bak WHERE rid=?', (rid,)).fetchall()
    old = {}
    for s in snap:
        old[s['qid']] = json.loads(s['payload'])
    # 重建后可能新生成 id 不同，先删该卷全部，再按旧快照插回（旧 id 优先复用）
    cur = [r['id'] for r in c.execute('SELECT id FROM questions WHERE resource_id=?', (rid,))]
    c.execute('DELETE FROM questions WHERE resource_id=?', (rid,))
    for qid, p in old.items():
        vals = [p.get(k) for k in COLS]
        c.execute('INSERT INTO questions(%s) VALUES(%s)' % (','.join(COLS), ','.join('?' * len(COLS))), vals)
    c.commit()
    n = c.execute('SELECT COUNT(*) FROM questions WHERE resource_id=?', (rid,)).fetchone()[0]
    a = c.execute('SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1', (rid,)).fetchone()[0]
    print('卷%s 已回滚：题 %d（原 %d 条快照），有答案 %d' % (rid, n, len(old), a))
print('全库在池', c.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0])
