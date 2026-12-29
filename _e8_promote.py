# -*- coding: utf-8 -*-
"""落库往返测试：记现状 → 落库 → 比 id/内容 → 从备份表还原 → 校验复原"""
import json
import sys
import os
import sqlite3

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config
import replay as R

RID = int(sys.argv[1])
PHASE = sys.argv[2] if len(sys.argv) > 2 else 'before'
SNAP = os.path.join('data', 'export', '_promote_%d.json' % RID)

COLS = ('id', 'seq', 'src_seq', 'stem', 'answer')


def grab():
    c = sqlite3.connect(config.DB_PATH, timeout=30)
    c.execute('PRAGMA busy_timeout=900000')
    rows = [dict(zip(COLS, r)) for r in c.execute(
        'SELECT %s FROM questions WHERE resource_id=? ORDER BY id' % ','.join(COLS), (RID,))]
    r = c.execute('SELECT question_count,answer_count FROM resources WHERE id=?', (RID,)).fetchone()
    c.close()
    return rows, list(r)


if PHASE == 'before':
    rows, cnt = grab()
    json.dump({'rows': rows, 'counts': cnt}, open(SNAP, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('记下 %d 题，resources 计数 %s → %s' % (len(rows), cnt, SNAP))

elif PHASE == 'restore':
    src = json.load(open(SNAP, encoding='utf-8'))
    c = sqlite3.connect(config.DB_PATH, timeout=30)
    c.execute('PRAGMA busy_timeout=900000')
    bak = '_replay_%d_bak' % RID
    have = c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (bak,)).fetchone()
    if not have:
        print('没有备份表 %s，拒绝还原' % bak)
        sys.exit(1)
    n_now = c.execute('SELECT COUNT(*) FROM questions WHERE resource_id=?', (RID,)).fetchone()[0]
    c.execute('DELETE FROM questions WHERE resource_id=?', (RID,))
    c.execute('INSERT INTO questions SELECT * FROM %s' % bak)
    c.execute('UPDATE resources SET question_count=?,answer_count=? WHERE id=?',
              (src['counts'][0], src['counts'][1], RID))
    c.commit()
    c.close()
    rows, cnt = grab()
    same = (len(rows) == len(src['rows']) and all(
        a['id'] == b['id'] and a['seq'] == b['seq'] and a['src_seq'] == b['src_seq']
        and (a['stem'] or '') == (b['stem'] or '') and (a['answer'] or '') == (b['answer'] or '')
        for a, b in zip(rows, src['rows'])))
    print('还原前 %d 题 → 还原后 %d 题，计数 %s' % (n_now, len(rows), cnt))
    print('逐字复原：%s' % ('是' if same else '否'))
    sys.exit(0 if same else 2)

elif PHASE == 'check':
    src = json.load(open(SNAP, encoding='utf-8'))
    rows, cnt = grab()
    old_ids = {r['id'] for r in src['rows']}
    new_ids = {r['id'] for r in rows}
    kept = len(old_ids & new_ids)
    print('落库前 %d 题 → 落库后 %d 题；id 保留 %d / %d；计数 %s → %s'
          % (len(src['rows']), len(rows), kept, len(old_ids), src['counts'], cnt))
    sys.exit(0 if kept == len(old_ids) else 3)
