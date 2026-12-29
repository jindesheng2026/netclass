# -*- coding: utf-8 -*-
"""验证「单卷入库打星」与全量回填口径一致：清空若干卷的 diff 字段，重算后逐条比对。"""
import sys, os, json
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import db, diffscore

RIDS = None
with db.db() as conn:
    rows = conn.execute("SELECT id FROM resources WHERE question_count BETWEEN 8 AND 30 "
                        "ORDER BY RANDOM() LIMIT 5").fetchall()
    RIDS = [r['id'] for r in rows]
    print('试点卷', RIDS)
    before = {}
    for rid in RIDS:
        for q in conn.execute("SELECT id, diff_score, diff_star, is_final FROM questions WHERE resource_id=?", (rid,)):
            before[q['id']] = (q['diff_score'], q['diff_star'], q['is_final'])
    print('原值 %d 条' % len(before))

# 清空
with db.db() as conn:
    for rid in RIDS:
        conn.execute("UPDATE questions SET diff_score=NULL, diff_star=NULL, is_final=0 WHERE resource_id=?", (rid,))
    print('已清零，复查 NULL 数：',
          conn.execute("SELECT COUNT(*) FROM questions WHERE resource_id IN (%s) AND diff_star IS NULL"
                       % ','.join('?' * len(RIDS)), tuple(RIDS)).fetchone()[0])

# 单卷重算
t = 0
with db.db() as conn:
    for rid in RIDS:
        n = diffscore.apply_rid(conn, rid)
        t += n
        print('  卷%d 重算 %d 题' % (rid, n))
    conn.commit()
    print('合计', t)

# 比对
with db.db() as conn:
    same = diff = 0
    samples = []
    for rid in RIDS:
        for q in conn.execute("SELECT id, diff_score, diff_star, is_final FROM questions WHERE resource_id=?", (rid,)):
            a = before.get(q['id'])
            b = (q['diff_score'], q['diff_star'], q['is_final'])
            if a == b:
                same += 1
            else:
                diff += 1
                if len(samples) < 6:
                    samples.append((q['id'], a, b))
    print('一致 %d 条，不一致 %d 条' % (same, diff))
    for s in samples:
        print('  #%s 原 %s → 新 %s' % s)
    print('阈值来源:', diffscore.load_thr(conn))
