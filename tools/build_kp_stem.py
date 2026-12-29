# -*- coding: utf-8 -*-
"""按题干关键词给数学题补知识点（kp）—— 只填空值，不覆盖已有

（tools/build_kp.py 是早期的勾股试点脚本，只打「勾股定理」一个标签，别动它。）

用法：
  python tools/build_kp_stem.py            # 干跑：统计 + 抽样
  python tools/build_kp_stem.py --run      # 写库

规则来源 kp_rules.RULES（顺序即优先级，一题一个 kp，判不出就空着）。
"""
import os
import sys
import sqlite3
import collections
import random

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
DB = os.path.join(BASE, 'data', 'app.db')

from kp_rules import kp_of

BATCH = 50000


def main():
    run = '--run' in sys.argv
    sample = 12
    if '--sample' in sys.argv:
        try:
            sample = int(sys.argv[sys.argv.index('--sample') + 1])
        except Exception:
            pass
    con = sqlite3.connect(DB, timeout=180)
    con.row_factory = sqlite3.Row
    con.execute('PRAGMA busy_timeout=180000')
    lo, qmax = con.execute("""SELECT MIN(q.id), MAX(q.id) FROM questions q JOIN resources r ON r.id=q.resource_id
                              WHERE r.subject='数学' AND coalesce(q.kp,'')=''""").fetchone()
    lo = lo or 1
    qmax = qmax or 1
    tot = con.execute("""SELECT COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id
                         WHERE r.subject='数学' AND coalesce(q.kp,'')=''""").fetchone()[0]
    print('待补 kp 的数学题 %d（id %d~%d）' % (tot, lo, qmax))

    cnt = collections.Counter()
    cat_n, cat_hit = collections.Counter(), collections.Counter()
    pool, updates, n_hit = [], [], 0
    cur_lo = lo
    while cur_lo <= qmax:
        hi = cur_lo + BATCH - 1
        rows = con.execute("""SELECT q.id, q.stem, r.category cat FROM questions q
                              JOIN resources r ON r.id=q.resource_id
                              WHERE r.subject='数学' AND coalesce(q.kp,'')='' AND q.id>=? AND q.id<=?""",
                           (cur_lo, hi)).fetchall()
        for r in rows:
            k = kp_of(r['stem'])
            cat_n[r['cat']] += 1
            if k:
                cnt[k] += 1
                cat_hit[r['cat']] += 1
                n_hit += 1
                if len(pool) < 4000:
                    pool.append((r['id'], k, (r['stem'] or '')[:60].replace('\n', ' ')))
                updates.append((k, r['id']))
        print('  [%d-%d] 累计命中 %d' % (cur_lo, hi, n_hit), flush=True)
        if run and updates:
            with con:
                con.executemany("UPDATE questions SET kp=? WHERE id=? AND coalesce(kp,'')=''", updates)
            updates = []
        cur_lo = hi + 1

    print('\n可判定 %d (%.1f%%)｜判定不了 %d' % (n_hit, 100.0 * n_hit / (tot or 1), tot - n_hit))
    print('\n按卷分类覆盖率：')
    for c, n in cat_n.most_common():
        print('  %-8s %7d ｜ 命中 %7d (%3.0f%%)' % (c or '未标', n, cat_hit[c], 100.0 * cat_hit[c] / n))
    print('\n知识点分布 Top20：')
    for k, n in cnt.most_common(20):
        print('  %-14s %7d' % (k, n))
    if pool:
        print('\n抽样 %d 条：' % sample)
        for x in random.sample(pool, min(sample, len(pool))):
            print('  #%-8s [%s] %s' % (x[0], x[1], x[2]))
    if run:
        left = con.execute("""SELECT COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id
                              WHERE r.subject='数学' AND coalesce(q.kp,'')<>''""").fetchone()[0]
        print('\n已写库。数学带 kp 的题：%d / 771900 (%.1f%%)' % (left, 100.0 * left / 771900))
    con.close()


if __name__ == '__main__':
    main()
