# -*- coding: utf-8 -*-
"""组卷抽题计时：旧条件（十几条 LIKE 逐行算） vs 新条件（pickable=1）

用法：python tools/bench_pick.py
"""
import os
import sqlite3
import statistics
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

DB = os.path.join(ROOT, 'data', 'app.db')
OLD_COND = (
    "length(trim(q.stem)) >= 8"
    " AND length(q.stem) <= CASE"
    " WHEN q.qtype IN ('solve','proof','解答','计算') THEN 2500"
    " WHEN q.qtype='fill' THEN 800"
    " WHEN q.qtype IN ('judge','multi') THEN 600"
    " WHEN r.subject='数学' THEN 320"
    " ELSE 800 END"
    " AND q.stem NOT LIKE '%典型例题%'"
    " AND q.stem NOT LIKE '%知识梳理%'"
    " AND q.stem NOT LIKE '%方法点拨%'"
    " AND q.stem NOT LIKE '%考点归纳%'"
    " AND q.stem NOT LIKE '%例题%'"
    " AND q.stem NOT LIKE '%【例%'"
    " AND NOT (length(q.stem) > 150 AND q.stem NOT LIKE '%求%' AND q.stem NOT LIKE '%计算%'"
    " AND q.stem NOT LIKE '%解%' AND q.stem NOT LIKE '%证明%' AND q.stem NOT LIKE '%化简%'"
    " AND q.stem NOT LIKE '%判断%' AND q.stem NOT LIKE '%？%' AND q.stem NOT LIKE '%?%'"
    " AND q.stem NOT LIKE '%（%）' AND q.stem NOT LIKE '%（ ）%')"
    " AND NOT (q.stem LIKE '%如图%' AND q.stem NOT LIKE '%【IMG:%'"
    " AND (q.images IS NULL OR q.images='' OR q.images='[]'))"
    " AND COALESCE(q.opts_bad,0)=0"
    " AND COALESCE(q.cond_bad,0)=0"
    " AND (q.stem NOT LIKE '%见解析%' AND q.stem NOT LIKE '%综上所述%'"
    " AND q.stem NOT LIKE '%故答案为%' AND q.stem NOT LIKE '%解析：%')"
    " AND (length(q.stem) - length(replace(q.stem,'【IMG:',''))) / 6"
    " + (length(q.stem) - length(replace(q.stem,'【FIG:',''))) / 6 <= 6"
    " AND (q.stem NOT LIKE '%【详解】%' AND q.stem NOT LIKE '%【解答】%'"
    " AND q.stem NOT LIKE '%【分析】%' AND q.stem NOT LIKE '%【点睛】%'"
    " AND q.stem NOT LIKE '原式=%' AND q.stem NOT LIKE '【答案】%')"
)

BASE = ("SELECT q.* FROM questions q JOIN resources r ON q.resource_id=r.id WHERE "
        "r.stage='初中' AND r.grade='七年级' AND r.subject=? AND q.has_answer=1 AND r.dup_of IS NULL "
        "AND COALESCE(r.internal_only,0)=0 AND (r.quality>=45 OR r.quality IS NULL) AND ")


def run(conn, sql, args, n=5):
    ts = []
    for _ in range(n):
        t = time.time()
        rows = conn.execute(sql, args).fetchall()
        ts.append(time.time() - t)
    return statistics.median(ts), len(rows)


def main():
    conn = sqlite3.connect(DB, timeout=60)
    for subject in ('数学', '物理', '英语'):
        old_sql = BASE + OLD_COND + ' ORDER BY random() LIMIT ?'
        new_sql = BASE + 'q.pickable=1 ORDER BY random() LIMIT ?'
        t_old, n_old = run(conn, old_sql, (subject, 120))
        t_new, n_new = run(conn, new_sql, (subject, 120))
        print('%-4s 旧 %7.3fs (%d 行) | 新 %7.3fs (%d 行) | 提速 %.1fx'
              % (subject, t_old, n_old, t_new, n_new, t_old / max(t_new, 0.001)))

    # 计划核对：确认走 idx_q_pick，不再逐行算 LIKE
    print('\n--- EXPLAIN 新条件 ---')
    sql = BASE.replace('r.stage=? AND ', '').replace("r.grade='七年级' AND ", '')
    for row in conn.execute('EXPLAIN QUERY PLAN SELECT q.id FROM questions q JOIN resources r ON q.resource_id=r.id '
                            "WHERE r.subject=? AND q.has_answer=1 AND r.dup_of IS NULL AND q.pickable=1 "
                            'ORDER BY random() LIMIT 120', ('数学',)):
        print('  ', row[3])
    conn.close()


if __name__ == '__main__':
    main()
