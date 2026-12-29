# -*- coding: utf-8 -*-
r"""给在池但缺解析的题，从「同指纹题」搬运解析（不凭空生成、不覆盖已有解析）。

依据：同一道题在不同卷里重复出现时，解析通常同源。只取组内最长的那份解析，
且要求 donor 与 receiver 的答案一致（答案都不同就别搬，那是 Q34 待裁决组）。
写库前逐题备份到 _review_bak，并记 q_review_log，可回滚。

用法：
  python tools\complete_analysis.py            干跑：统计 + 抽样
  python tools\complete_analysis.py --apply    写库
"""
import argparse
import json
import os
import sqlite3
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
DB = os.path.join(ROOT, 'data', 'app.db')


def build(c):
    """返回 [(qid, rid, donor_qid, analysis)]；一次分组查询，避免逐题扫库。"""
    rows = c.execute("""SELECT f.fp, q.id, q.resource_id, q.answer, q.analysis,
                               q.has_answer, q.pickable
                        FROM question_fp f JOIN questions q ON q.id=f.qid
                        WHERE q.has_answer=1 AND q.pickable=1""").fetchall()
    groups = {}
    for fp, qid, rid, ans, ana, ha, pk in rows:
        groups.setdefault(fp, []).append((qid, rid, (ans or '').strip(), ana or ''))
    out = []
    for fp, items in groups.items():
        # 含 【IMG:…】 的解析属于 donor 那卷的图片目录，搬到别的卷会破图，直接放弃
        donors = [x for x in items if len(x[3].strip()) >= 12 and '【IMG:' not in x[3]]
        needy = [x for x in items if len(x[3].strip()) < 12]
        if not donors or not needy:
            continue
        # 按答案分组，只在答案一致的题之间搬；选最长解析做 donor
        pool = {}
        for d in donors:
            a = d[2]
            if a not in pool or len(d[3]) > len(pool[a][3]):
                pool[a] = d
        for n in needy:
            d = pool.get(n[2])
            if d and d[0] != n[0]:
                out.append((n[0], n[1], d[0], d[3]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    c = sqlite3.connect(DB, timeout=180)
    c.execute('PRAGMA busy_timeout=180000')
    c.execute("""CREATE TABLE IF NOT EXISTS _review_bak(
        id INTEGER PRIMARY KEY AUTOINCREMENT, qid INTEGER, rid INTEGER, code TEXT,
        old_fields TEXT, new_fields TEXT, note TEXT, uid INTEGER, at TEXT)""")
    c.execute("""CREATE TABLE IF NOT EXISTS q_review_log(
        id INTEGER PRIMARY KEY AUTOINCREMENT, qid INTEGER, rid INTEGER, code TEXT,
        action TEXT, detail TEXT, uid INTEGER, at TEXT)""")
    t0 = time.time()
    cand = build(c)
    print('可从同题搬运解析的题：%d（%.1fs）' % (len(cand), time.time() - t0))
    for x in cand[:8]:
        print('  #%d <- #%d  %s' % (x[0], x[2], x[3][:70].replace('\n', ' ')))
    if not a.apply:
        print('预览模式，未写库（--apply 才写）')
        c.close()
        return
    now = time.strftime('%Y-%m-%d %H:%M:%S')
    n = 0
    with c:
        for qid, rid, donor, ana in cand:
            cur = c.execute('SELECT analysis FROM questions WHERE id=?', (qid,)).fetchone()
            if not cur or (cur[0] or '').strip():
                continue
            c.execute("""INSERT INTO _review_bak(qid,rid,code,old_fields,new_fields,note,uid,at)
                         VALUES(?,?,?,?,?,?,?,?)""",
                      (qid, rid, 'ANAFILL', json.dumps({'analysis': ''}, ensure_ascii=False),
                       json.dumps({'analysis': ana[:200]}, ensure_ascii=False),
                       '同题解析搬运，来源题 #%d' % donor, 0, now))
            c.execute('UPDATE questions SET analysis=? WHERE id=?', (ana, qid))
            c.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                         VALUES(?,?,?,?,?,?,?)""",
                      (qid, rid, 'ANAFILL', 'analysis_from_twin',
                       '同题 #%d 搬运解析' % donor, 0, now))
            n += 1
    print('已写库 %d 题（旧值在 _review_bak，可按 code=ANAFILL 回滚）' % n)
    left = c.execute("""SELECT COUNT(*) FROM questions
                        WHERE has_answer=1 AND pickable=1
                        AND (analysis IS NULL OR TRIM(analysis)='')""").fetchone()[0]
    print('在池仍缺解析：%d' % left)
    c.close()


if __name__ == '__main__':
    main()
