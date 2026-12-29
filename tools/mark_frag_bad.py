# -*- coding: utf-8 -*-
"""把「公式碎片/分式断行」的题标 cond_bad=1（题面读不通，不进自动组卷），并出清单。

判据同 tools/audit.py 的 formula_frag：`（ ）` 后紧跟数字，或分子分母被拆成两行。
用法：python tools/mark_frag_bad.py [dry|run]
"""
import csv
import json
import os
import re
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DB_PATH  # noqa: E402

RE_FRAG = re.compile(r'（\s*）\s*\n?\s*[－\-−]?\d|\(\s*\)\s*\n\s*\d')


def main(mode='dry'):
    conn = sqlite3.connect(DB_PATH, timeout=60)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("""SELECT q.id, q.resource_id, q.stem, q.cond_bad, r.name rname, r.path rpath,
                                  r.stage, r.grade, r.subject
                           FROM questions q JOIN resources r ON q.resource_id=r.id
                           WHERE r.dup_of IS NULL AND q.cond_bad=0
                             AND (q.stem LIKE '%（%）%' OR q.stem LIKE '%()%')""").fetchall()
    todo, bak, report = [], [], []
    for r in rows:
        if not RE_FRAG.search(r['stem'] or ''):
            continue
        todo.append(r['id'])
        bak.append({'id': r['id'], 'cond_bad': r['cond_bad']})
        report.append((r['id'], r['resource_id'], r['stage'], r['grade'], r['subject'],
                       r['rname'], r['rpath'], (r['stem'] or '')[:100].replace('\n', ' ')))
    if mode == 'run':
        for i in range(0, len(todo), 500):
            c = todo[i:i + 500]
            conn.execute('UPDATE questions SET cond_bad=1 WHERE id IN (%s)' % ','.join('?' * len(c)), c)
            # 缺条件的题同时退出可选题池（规则见 pick_rules.py）
            conn.execute('UPDATE questions SET pickable=0 WHERE id IN (%s)' % ','.join('?' * len(c)), c)
        conn.commit()
    conn.close()
    base = os.path.dirname(DB_PATH)
    with open(os.path.join(base, '_frag_bak.json'), 'w', encoding='utf-8') as f:
        json.dump(bak, f, ensure_ascii=False)
    with open(os.path.join(base, '公式碎片_清单.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['题ID', '卷ID', '学段', '年级', '学科', '卷名', '原卷路径', '题干前100字'])
        w.writerows(report)
    print('%s：标 cond_bad %d 道（备份 data/_frag_bak.json，清单 data/公式碎片_清单.csv）' % (mode, len(todo)))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'dry')
