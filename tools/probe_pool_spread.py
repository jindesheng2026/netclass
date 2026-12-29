# -*- coding: utf-8 -*-
"""对比两种抽样方式拿到的题在「不同资源卷」上的分散度

A: ORDER BY random() LIMIT 400（现用）
B: 6 个随机窗口 × 80 条（候选优化）
"""
import os
import random
import sqlite3
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
DB = os.path.join(ROOT, 'data', 'app.db')

BASE = ("SELECT q.id, q.resource_id FROM questions q JOIN resources r ON q.resource_id=r.id "
        "WHERE r.stage='初中' AND r.grade='七年级' AND r.subject=? AND q.has_answer=1 "
        "AND r.dup_of IS NULL AND COALESCE(r.internal_only,0)=0 AND q.pickable=1")


def spread(rows):
    res = set(r[1] for r in rows)
    from collections import Counter
    c = Counter(r[1] for r in rows)
    return len(rows), len(res), c.most_common(1)[0][1] if c else 0


def main():
    conn = sqlite3.connect(DB, timeout=60)
    for subject in ('数学', '物理', '英语'):
        t = time.time()
        a = conn.execute(BASE + ' ORDER BY random() LIMIT 400', (subject,)).fetchall()
        ta = time.time() - t
        qmax = conn.execute('SELECT MAX(id) FROM questions').fetchone()[0]
        span = max(3000, qmax // 40)
        t = time.time()
        b, seen = [], set()
        for _ in range(6):
            st = random.randint(1, max(1, qmax - span))
            for r in conn.execute(BASE + ' AND q.id>=? AND q.id<? ORDER BY q.id LIMIT 80',
                                  (subject, st, st + span)):
                if r[0] not in seen:
                    seen.add(r[0])
                    b.append(r)
        tb = time.time() - t
        print('%s A(random) %.3fs 题%d 卷%d 单卷最多%d | B(窗口) %.3fs 题%d 卷%d 单卷最多%d'
              % ((subject, ta) + spread(a) + (tb,) + spread(b)))
    conn.close()


if __name__ == '__main__':
    main()
