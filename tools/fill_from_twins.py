# -*- coding: utf-8 -*-
"""从已答副本给同题补答案（严格口径，默认只预览）

判定同一道题：题干指纹一致 + 题型一致 + 选择题选项完全一致 + 组内答案唯一。
任何一个条件不满足就不补——这套口径和 clean_fp_conflicts.py 一致，
避免再次出现"同题干不同题，答案张冠李戴"。

用法：
  python tools/fill_from_twins.py            # 预览：能补多少、影响多少卷
  python tools/fill_from_twins.py --apply    # 写库（先自动留档 CSV）
"""
import csv
import json
import os
import re
import sqlite3
import sys
import time
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')
OUT = os.path.join(ROOT, 'data', 'export')


def fp(stem, n=26):
    s = re.sub(r'【IMG:[^】]*】', '', stem or '')
    s = re.sub(r'^\s*(?:第)?\d{1,3}\s*[．.、,，)）:：]\s*', '', s)
    s = re.sub(r'[\s，。；：、．,.;:()（）\[\]【】“”"\'‘’—－\-]', '', s)
    return s[:n], len(s)


def opt_key(opts):
    try:
        arr = json.loads(opts) if opts else []
    except Exception:
        return ''
    if not isinstance(arr, list):
        return ''
    return '|'.join(re.sub(r'\s+', '', str(x)) for x in arr)


def main():
    apply_ = '--apply' in sys.argv
    c = sqlite3.connect(DB, timeout=60)
    c.row_factory = sqlite3.Row

    src = defaultdict(set)
    for r in c.execute("""SELECT stem, answer, qtype, options FROM questions q
                          JOIN resources r ON r.id=q.resource_id
                          WHERE q.has_answer=1 AND COALESCE(q.answer,'')<>'' AND length(q.stem)>8
                          AND r.dup_of IS NULL"""):
        k, ln = fp(r['stem'])
        if len(k) < 12:
            continue
        t = r['qtype'] or ''
        opt = opt_key(r['options']) if t in ('choice', 'multi') else ''
        src[(k, ln // 8, t, opt)].add((r['answer'] or '').strip())

    todo = []
    for r in c.execute("""SELECT q.id, q.resource_id, q.stem, q.qtype, q.options FROM questions q
                          JOIN resources r ON r.id=q.resource_id
                          WHERE q.has_answer=0 AND length(q.stem)>10 AND r.dup_of IS NULL"""):
        k, ln = fp(r['stem'])
        if len(k) < 12:
            continue
        t = r['qtype'] or ''
        opt = opt_key(r['options']) if t in ('choice', 'multi') else ''
        hit = src.get((k, ln // 8, t, opt))
        if hit and len(hit) == 1:
            todo.append((r['id'], r['resource_id'], t, list(hit)[0], (r['stem'] or '')[:60]))

    rids = sorted({t[1] for t in todo})
    print('严格口径可补：%d 道，分布在 %d 张卷' % (len(todo), len(rids)))

    # 模拟补后 answer_count 变化
    add = defaultdict(int)
    for t in todo:
        add[t[1]] += 1
    before = dict(c.execute('SELECT id, answer_count FROM resources WHERE dup_of IS NULL').fetchall())
    new_open = 0
    for rid in rids:
        old = before.get(rid, 0) or 0
        if old < 3 <= old + add[rid]:
            new_open += 1
    print('补后新达到可开考（≥3 题）：%d 张卷' % new_open)
    cur_open = c.execute('SELECT COUNT(*) FROM resources WHERE dup_of IS NULL AND answer_count>=3').fetchone()[0]
    print('可开考卷：%d → 预计 %d' % (cur_open, cur_open + new_open))

    print('\n抽样 8 条（题号 / 题型 / 将写入的答案 / 题干）：')
    for t in todo[:8]:
        print('  #%s %s ← %s ｜ %s' % (t[0], t[2], t[3][:30], t[4]))

    if not apply_:
        print('\n（预览模式，未改库）')
        c.close()
        return 0

    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, '同题补答案_%s.csv' % time.strftime('%Y%m%d%H%M%S'))
    with open(p, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['question_id', 'resource_id', 'qtype', '写入答案', '题型', '题干前60字'])
        for t in todo:
            w.writerow([t[0], t[1], t[2], t[3], t[2], t[4]])
    for qid, rid, _t, ans, _s in todo:
        c.execute('UPDATE questions SET answer=?, has_answer=1 WHERE id=?', (ans, qid))
    agg = dict(c.execute("""SELECT resource_id, COUNT(*) FROM questions
                            WHERE has_answer=1 AND COALESCE(opts_bad,0)=0
                            GROUP BY resource_id""").fetchall())
    for rid in rids:
        c.execute('UPDATE resources SET answer_count=? WHERE id=?', (agg.get(rid, 0), rid))
    c.commit()
    left = c.execute('SELECT COUNT(*) FROM questions WHERE has_answer=1').fetchone()[0]
    print('\n已写入 %d 道，重算 %d 张卷；当前有答案题 %d' % (len(todo), len(rids), left))
    print('留档 %s（可据此回滚）' % os.path.basename(p))
    c.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
