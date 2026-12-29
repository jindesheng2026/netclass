# -*- coding: utf-8 -*-
r"""把「同指纹跨卷答案分歧」的少数派题标成 ans_conflict（warn，不出池不改答案）。

复用 tools/volume_health.py 的冲突清单口径；qa.save 写 quality_flags，
sev=2 只留痕，绝不自动改写答案——答案口径必须由老师裁决。

用法：
  python tools\flag_answer_conflicts.py --dry     预览
  python tools\flag_answer_conflicts.py --apply   写入
"""
import argparse
import os
import sqlite3
import sys
import time
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import qa
import tools.volume_health as vh


def build(conn):
    groups = vh.conflicts(conn)
    findings = []
    now = time.strftime('%Y-%m-%d %H:%M:%S')
    for g in groups:
        qids = [int(x) for x in (g['qids'] or '').split(',') if x.isdigit()]
        rows = conn.execute(
            'SELECT id, resource_id, TRIM(COALESCE(answer,\'\')) a FROM questions WHERE id IN (%s)'
            % ','.join('?' * len(qids)), qids).fetchall()
        cnt = Counter(qa.norm_answer(r[2]) for r in rows)
        if len(cnt) < 2:
            continue
        top = max(cnt.values())
        for qid, rid, a in rows:
            if cnt[qa.norm_answer(a)] >= top:
                continue
            findings.append({
                'qid': qid, 'rid': rid, 'flag': 'ans_conflict', 'sev': 2,
                'detail': '同题跨卷答案分歧：%r 占 %d 票，多数派 %d 票（待人工裁决）'
                          % (a[:30], cnt[qa.norm_answer(a)], top),
                'patch': None,
            })
    return groups, findings


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    c = sqlite3.connect(qa.DB, timeout=120)
    c.row_factory = sqlite3.Row
    c.execute('PRAGMA busy_timeout=120000')
    groups, fs = build(c)
    print('冲突组 %d，涉及题 %d；少数派待标记 %d 题' %
          (len(groups), sum(g['n'] for g in groups), len(fs)))
    for f in fs[:6]:
        print('  #%d %s' % (f['qid'], f['detail'][:80]))
    if a.apply:
        n = qa.save(c, fs, source='ans_conflict_scan')
        c.commit()
        print('写入 quality_flags %d 条（sev=2，未出池、未改答案）' % n)
    else:
        print('预览模式，未写库（--apply 才写）')
    c.close()


if __name__ == '__main__':
    main()
