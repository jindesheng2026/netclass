# -*- coding: utf-8 -*-
r"""黄金集回填与判据回归。

1) 从 q_review_log 里老师「手工改过答案」的题回填 golden_truth（当前答案即人工确认值）；
2) 用黄金集跑 qa.check_q，看现行结构判据会不会把人工确认过的题判成坏题（疑似误伤）。

用法：
  python tools\golden_backfill.py            干跑
  python tools\golden_backfill.py --apply   回填
  python tools\golden_backfill.py --regress 判据回归报告
"""
import argparse
import json
import os
import sqlite3
import sys
import time
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import qa

DB = os.path.join(ROOT, 'data', 'app.db')


def candidates(c):
    rows = c.execute("""SELECT qid, rid, detail, at FROM q_review_log
                        WHERE action='manual_edit' ORDER BY id""").fetchall()
    out = {}
    for qid, rid, detail, at in rows:
        try:
            d = json.loads(detail or '{}')
        except Exception:
            continue
        if 'answer' not in (d.get('改') or []):
            continue
        out[qid] = (rid, d.get('备注') or '', at)
    return out


def backfill(c, apply_=False):
    cand = candidates(c)
    have = {r[0] for r in c.execute('SELECT qid FROM golden_truth')}
    todo = {q: v for q, v in cand.items() if q not in have}
    print('历史人工改答案题 %d，黄金集已有 %d，可新增 %d' % (len(cand), len(have), len(todo)))
    if not apply_:
        print('预览模式（--apply 才写）')
        return 0
    now = time.strftime('%Y-%m-%d %H:%M:%S')
    n = 0
    with c:
        for qid, (rid, note, at) in todo.items():
            q = c.execute('SELECT stem,answer,analysis FROM questions WHERE id=?', (qid,)).fetchone()
            if not q or not (q[1] or '').strip():
                continue
            c.execute("""INSERT OR IGNORE INTO golden_truth(qid,rid,engine,stem,answer,analysis,note,taken_at)
                         VALUES(?,?,?,?,?,?,?,?)""",
                      (qid, rid, 'manual_review', q[0], q[1], q[2],
                       ('历史人工裁决：' + note)[:200], at or now))
            n += 1
    print('回填 golden_truth %d 条' % n)
    return n


def regress(c):
    rows = c.execute("""SELECT g.qid, g.answer, q.stem, q.options, q.analysis
                        FROM golden_truth g JOIN questions q ON q.id=g.qid""").fetchall()
    hit = Counter()
    bad = []
    for qid, ans, stem, opts, ana in rows:
        q = {'id': qid, 'stem': stem or '', 'options': opts or '',
             'answer': ans or '', 'analysis': ana or ''}
        try:
            fs = qa.check_q(q)
        except Exception:
            continue
        for flag, sev, detail in fs:
            hit[flag] += 1
            if sev == 1:
                bad.append((qid, flag))
    print('黄金集 %d 题，被结构判据命中 %d 次；其中 block 级 %d 次' %
          (len(rows), sum(hit.values()), len(bad)))
    for flag, n in hit.most_common(15):
        print('  %-22s %d' % (flag, n))
    if bad:
        print('疑似误伤样例（人工确认过却仍被 block 判据命中）：')
        for qid, flag in bad[:10]:
            print('  #%d %s' % (qid, flag))
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--regress', action='store_true')
    a = ap.parse_args()
    c = sqlite3.connect(DB, timeout=120)
    if a.regress:
        regress(c)
    else:
        backfill(c, a.apply)
        if a.apply:
            regress(c)
    c.close()


if __name__ == '__main__':
    main()
