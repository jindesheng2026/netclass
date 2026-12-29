# -*- coding: utf-8 -*-
"""清理历史脏数据（孤儿题/孤儿答题/孤儿考试/失效去重标记/题号对不上）

带 --apply 才写库，写之前先把要动的东西导出成 CSV 留档。

用法：python tools/clean_orphans.py            # 预览
      python tools/clean_orphans.py --apply
"""
import csv
import json
import os
import sqlite3
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')
OUT = os.path.join(ROOT, 'data', 'export')


def conn():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c


def main():
    apply = '--apply' in sys.argv
    os.makedirs(OUT, exist_ok=True)
    stamp = time.strftime('%Y%m%d%H%M%S')
    c = conn()

    orphan_q = c.execute("""SELECT q.id, q.resource_id, q.seq, q.qtype, q.has_answer,
                                   substr(q.stem,1,80) stem
                            FROM questions q WHERE NOT EXISTS
                            (SELECT 1 FROM resources r WHERE r.id=q.resource_id)""").fetchall()
    orphan_ans = c.execute("""SELECT a.id, a.exam_id, a.question_id FROM answers a
                              WHERE NOT EXISTS (SELECT 1 FROM exams e WHERE e.id=a.exam_id)""").fetchall()
    orphan_ex = c.execute("""SELECT e.id, e.user_id, e.status, e.title FROM exams e
                             WHERE NOT EXISTS (SELECT 1 FROM users u WHERE u.id=e.user_id)""").fetchall()
    bad_dup = c.execute("""SELECT r.id, r.name, r.dup_of FROM resources r
                           WHERE r.dup_of IS NOT NULL AND NOT EXISTS
                           (SELECT 1 FROM resources p WHERE p.id=r.dup_of)""").fetchall()

    print('孤儿题        %d（占用 985 个已删除的资源 id）' % len(orphan_q))
    print('孤儿答题记录  %d' % len(orphan_ans))
    print('孤儿考试      %d' % len(orphan_ex))
    print('失效去重标记  %d 张卷（当前被默认隐藏）' % len(bad_dup))

    def dump(name, rows, fields):
        p = os.path.join(OUT, '%s_%s.csv' % (name, stamp))
        with open(p, 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.writer(f)
            w.writerow(fields)
            for r in rows:
                w.writerow([r[k] for k in fields])
        print('  留档 %s（%d 条）' % (os.path.basename(p), len(rows)))
        return p

    if orphan_q:
        dump('孤儿题', orphan_q, ['id', 'resource_id', 'seq', 'qtype', 'has_answer', 'stem'])
    if orphan_ans:
        dump('孤儿答题', orphan_ans, ['id', 'exam_id', 'question_id'])
    if orphan_ex:
        dump('孤儿考试', orphan_ex, ['id', 'user_id', 'status', 'title'])
    if bad_dup:
        dump('失效去重标记', bad_dup, ['id', 'name', 'dup_of'])

    # 题号与答题记录对不上的考试：以 answers 为准回写 question_ids
    fix_ex = []
    for e in c.execute('SELECT id, question_ids FROM exams'):
        ids = json.loads(e['question_ids'] or '[]')
        got = [x[0] for x in c.execute('SELECT question_id FROM answers WHERE exam_id=? ORDER BY seq',
                                       (e['id'],))]
        if set(got) != set(ids):
            fix_ex.append((e['id'], len(ids), len(got)))
    print('题号与答题对不上的考试 %d 场' % len(fix_ex), fix_ex[:12])

    if not apply:
        print('\n（预览模式，未改库；加 --apply 执行）')
        c.close()
        return 0

    print('\n开始清理…')
    if orphan_ex:
        ids = [x['id'] for x in orphan_ex]
        ph = ','.join('?' * len(ids))
        c.execute('DELETE FROM answers WHERE exam_id IN (%s)' % ph, ids)
        c.execute('DELETE FROM exams WHERE id IN (%s)' % ph, ids)
        print('  删孤儿考试 %d 场' % len(ids))
    if orphan_ans:
        ids = [x['id'] for x in orphan_ans]
        ph = ','.join('?' * len(ids))
        c.execute('DELETE FROM answers WHERE id IN (%s)' % ph, ids)
        print('  删孤儿答题 %d 条' % len(ids))
    if orphan_q:
        ids = [x['id'] for x in orphan_q]
        for i in range(0, len(ids), 500):
            chunk = ids[i:i + 500]
            ph = ','.join('?' * len(chunk))
            c.execute('DELETE FROM questions WHERE id IN (%s)' % ph, chunk)
        print('  删孤儿题 %d 道' % len(ids))
    if bad_dup:
        ids = [x['id'] for x in bad_dup]
        ph = ','.join('?' * len(ids))
        c.execute('UPDATE resources SET dup_of=NULL WHERE id IN (%s)' % ph, ids)
        print('  恢复被误隐藏的卷 %d 张' % len(ids))
    for eid, a, b in fix_ex:
        got = [x[0] for x in c.execute('SELECT question_id FROM answers WHERE exam_id=? ORDER BY seq', (eid,))]
        c.execute('UPDATE exams SET question_ids=? WHERE id=?', (json.dumps(got), eid))
    if fix_ex:
        print('  按答题记录回写题号 %d 场' % len(fix_ex))

    c.commit()
    total = c.execute('SELECT COUNT(*) FROM questions').fetchone()[0]
    print('\n完成。questions 现有 %d 道' % total)
    c.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
