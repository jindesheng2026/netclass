# -*- coding: utf-8 -*-
r"""题级质量分（独立表 question_quality，不改 questions、不改 pickable、不改抽题逻辑）。

分数 0-100，用于质量看板与后续「按分加权抽题」的开关：
  答案置信 40（有答案 40，被 Q34 标为少数派降到 20）
  解析完整 20、知识点覆盖 20、图片完好 10、来源卷等级 10（A/B/C/D = 10/7/4/1）

用法：
  python tools\build_quality_score.py            干跑：分布 + 低分样例
  python tools\build_quality_score.py --apply    写表（可重复跑）
"""
import argparse
import os
import sqlite3
import sys
import time
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
DB = os.path.join(ROOT, 'data', 'app.db')

VG = {'A': 10, 'B': 7, 'C': 4, 'D': 1}


def build(c):
    flags = {}
    for qid, flag in c.execute('SELECT qid, flag FROM quality_flags WHERE active=1'):
        flags.setdefault(qid, set()).add(flag)
    vg = {rid: g for rid, g in c.execute('SELECT rid, grade FROM volume_health')}
    sql = """SELECT q.id, q.resource_id,
                    CASE WHEN TRIM(COALESCE(q.analysis,''))<>'' THEN 1 ELSE 0 END anl,
                    CASE WHEN COALESCE(q.points,'') NOT IN ('','[]') OR COALESCE(q.kp,'')<>'' THEN 1 ELSE 0 END kp,
                    CASE WHEN q.stem LIKE '%【IMG:%' THEN 1 ELSE 0 END img
             FROM questions q WHERE q.has_answer=1 AND q.pickable=1"""
    now = time.strftime('%Y-%m-%d %H:%M:%S')
    out = []
    for qid, rid, anl, kp, img in c.execute(sql):
        f = flags.get(qid, set())
        s = 40 if 'ans_conflict' not in f else 20
        s += 20 * anl + 20 * kp
        s += 0 if (img and 'img_missing' in f) else 10
        s += VG.get(vg.get(rid, 'C'), 4)
        out.append((qid, rid, s, 40 if 'ans_conflict' not in f else 20,
                    anl, kp, img, vg.get(rid, ''), now))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    c = sqlite3.connect(DB, timeout=180)
    c.execute('PRAGMA busy_timeout=180000')
    t0 = time.time()
    rows = build(c)
    dist = Counter(r[2] for r in rows)
    bands = Counter()
    for s in (r[2] for r in rows):
        bands['A 90-100' if s >= 90 else 'B 75-89' if s >= 75 else
              'C 60-74' if s >= 60 else 'D <60'] += 1
    print('在池题 %d，算分 %.1fs' % (len(rows), time.time() - t0))
    for b in ('A 90-100', 'B 75-89', 'C 60-74', 'D <60'):
        print('  %-10s %7d (%.1f%%)' % (b, bands[b], 100.0 * bands[b] / (len(rows) or 1)))
    print('  平均分 %.1f' % (sum(r[2] for r in rows) / (len(rows) or 1)))
    if not a.apply:
        print('预览模式（--apply 才写）')
        c.close()
        return
    c.execute("""CREATE TABLE IF NOT EXISTS question_quality(
        qid INTEGER PRIMARY KEY, rid INTEGER, score INTEGER, ans_conf INTEGER,
        anl INTEGER, kp INTEGER, img INTEGER, vol_grade TEXT, at TEXT)""")
    c.execute('CREATE INDEX IF NOT EXISTS ix_qq_score ON question_quality(score)')
    with c:
        c.executemany('INSERT OR REPLACE INTO question_quality VALUES(?,?,?,?,?,?,?,?,?)', rows)
    print('已写入 question_quality %d 行' % len(rows))
    c.close()


if __name__ == '__main__':
    main()
