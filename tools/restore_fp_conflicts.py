# -*- coding: utf-8 -*-
"""把"错填答案清除"导出的 CSV 回灌回库（回滚用）

CSV 由 tools/clean_fp_conflicts.py 生成，字段：question_id / resource_id / qtype /
原答案 / 组内答案 / 组内题数 / 题干前60字

用法：
  python tools/restore_fp_conflicts.py data/export/错填答案清除_xxxx.csv           # 预览
  python tools/restore_fp_conflicts.py data/export/错填答案清除_xxxx.csv --apply   # 写回
"""
import csv
import os
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')


def main():
    if len(sys.argv) < 2:
        print('用法：python tools/restore_fp_conflicts.py <CSV> [--apply]')
        return 1
    path = sys.argv[1]
    if not os.path.isabs(path):
        path = os.path.join(ROOT, path)
    if not os.path.exists(path):
        print('找不到文件：%s' % path)
        return 1
    apply_ = '--apply' in sys.argv

    rows = list(csv.DictReader(open(path, encoding='utf-8-sig')))
    rows = [r for r in rows if (r.get('原答案') or '').strip()]
    print('CSV %s，可回灌 %d 条' % (os.path.basename(path), len(rows)))

    c = sqlite3.connect(DB, timeout=60)
    c.row_factory = sqlite3.Row
    # 只回灌"当前还是没有答案"的题，避免覆盖老师已经重填过的新答案
    todo, skipped = [], 0
    for r in rows:
        q = c.execute('SELECT id, has_answer, answer FROM questions WHERE id=?',
                      (int(r['question_id']),)).fetchone()
        if not q:
            continue
        if (q['has_answer'] or 0) == 1 and (q['answer'] or '').strip():
            skipped += 1
            continue
        todo.append((r['原答案'].strip(), q['id']))
    print('可写回 %d 条，跳过 %d 条（已有新答案，不覆盖）' % (len(todo), skipped))
    if not apply_:
        print('（预览模式，未改库；加 --apply 执行）')
        c.close()
        return 0

    rids = set()
    for ans, qid in todo:
        row = c.execute('SELECT resource_id FROM questions WHERE id=?', (qid,)).fetchone()
        c.execute('UPDATE questions SET answer=?, has_answer=1 WHERE id=?', (ans, qid))
        if row:
            rids.add(row[0])
    agg = dict(c.execute("""SELECT resource_id, COUNT(*) FROM questions
                            WHERE has_answer=1 AND COALESCE(opts_bad,0)=0
                            GROUP BY resource_id""").fetchall())
    for rid in rids:
        c.execute('UPDATE resources SET answer_count=? WHERE id=?', (agg.get(rid, 0), rid))
    c.commit()
    left = c.execute('SELECT COUNT(*) FROM questions WHERE has_answer=1').fetchone()[0]
    print('已写回 %d 条，重算 %d 张卷；当前可判分题 %d' % (len(todo), len(rids), left))
    c.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
