# -*- coding: utf-8 -*-
r"""黄金集扩容为回归基线（P1-5）。

来源：
  A. adopt 日志：裁决台 conflict_adopt 已经把 180 组代表题写进 golden_truth
     （engine=conflict_audit），这里做核对，不重复写。
  B. 高置信同指纹组：组内 >=3 题、答案经 qa.norm_answer 归一后唯一、
     不含 【IMG:】、来自 >=2 卷、无 active 冲突标记 —— 多卷一致本身就是
     强证据，选 1 题作回归基线（engine=fp_consensus）。

黄金集是「改判据别误伤人工确认过的题」的回归基线，不是越大越好，
所以 B 类设上限，避免把 regress 拖慢。

用法：
  python tools\golden_expand.py              干跑
  python tools\golden_expand.py --apply      写入并跑 --regress
  python tools\golden_expand.py --regress    只跑回归报告
"""
import argparse
import os
import sqlite3
import sys
import time
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
DB = os.path.join(ROOT, 'data', 'app.db')

import qa
from golden_backfill import regress

LIMIT = 400


def candidates(c):
    rows = c.execute("""SELECT f.fp, q.id, q.resource_id, q.answer, q.stem, q.analysis
                        FROM question_fp f JOIN questions q ON q.id=f.qid
                        WHERE q.has_answer=1 AND q.pickable=1""").fetchall()
    active = {r[0] for r in c.execute(
        "SELECT qid FROM quality_flags WHERE active=1 AND flag='ans_conflict'")}
    have = {r[0] for r in c.execute('SELECT qid FROM golden_truth')}
    g = {}
    for fp, qid, rid, ans, stem, ana in rows:
        g.setdefault(fp, []).append((qid, rid, (ans or '').strip(), stem or '', ana or ''))
    out = []
    for fp, items in g.items():
        if len(items) < 3:
            continue
        if len({rid for _, rid, _, _, _ in items}) < 2:
            continue
        ans = [x[2] for x in items]
        if any('【IMG:' in a for a in ans) or any(not a for a in ans):
            continue
        if len({qa.norm_answer(a) for a in ans}) != 1:
            continue
        if any(x[0] in active or x[0] in have for x in items):
            continue
        # 选组内 id 最小的题作代表
        rep = min(items, key=lambda x: x[0])
        out.append((rep[0], rep[1], rep[2], rep[3], rep[4], len(items)))
    out.sort(key=lambda x: (-x[5], x[0]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--regress', action='store_true')
    a = ap.parse_args()
    c = sqlite3.connect(DB, timeout=180)
    c.execute('PRAGMA busy_timeout=180000')
    print('当前 golden_truth:', c.execute('SELECT COUNT(*) FROM golden_truth').fetchone()[0])
    print('  engine 分布:', dict(c.execute('SELECT engine,COUNT(*) FROM golden_truth GROUP BY engine').fetchall()))
    print('  adopt 组已入集:', c.execute(
        "SELECT COUNT(*) FROM golden_truth WHERE engine='conflict_audit'").fetchone()[0])
    if a.regress:
        regress(c)
        c.close()
        return
    cand = candidates(c)
    print('高置信同指纹组 %d（取上限 %d）' % (len(cand), LIMIT))
    for x in cand[:6]:
        print('  #%d 卷%d 组内%d题 答案=%r' % (x[0], x[1], x[5], x[2][:40]))
    if not a.apply:
        print('预览模式（--apply 才写）')
        c.close()
        return
    todo = cand[:LIMIT]
    now = time.strftime('%Y-%m-%d %H:%M:%S')
    n = 0
    with c:
        for qid, rid, ans, stem, ana, cnt in todo:
            c.execute("""INSERT OR IGNORE INTO golden_truth(qid,rid,engine,stem,answer,analysis,note,taken_at)
                         VALUES(?,?,?,?,?,?,?,?)""",
                      (qid, rid, 'fp_consensus', stem, ans, ana,
                       '高置信同指纹组：%d 题多卷答案一致' % cnt, now))
            n += 1
    print('新增 golden_truth %d 条，总计 %d' % (n, c.execute('SELECT COUNT(*) FROM golden_truth').fetchone()[0]))
    regress(c)
    c.close()


if __name__ == '__main__':
    main()
