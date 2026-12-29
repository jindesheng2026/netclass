# -*- coding: utf-8 -*-
"""清除"同题干但答案互相矛盾"的历史错填答案

背景：旧版补答案只按题干指纹传播（不看题型、不看选项），把选择题答案抄到了
选项顺序不同的副本上，也把判断题/填空题的答案混在一起。修好传播逻辑后，
历史错填的答案无法判断哪份正确，只能全部退回"待补答案"，由老师重填。

判定口径与修复后的传播规则一致：
  题干指纹（去标点前 26 字 + 长度分桶 ±8）相同
  且 题型相同
  且 选择题/多选题的选项内容完全一致
组内出现两种以上答案 → 整组清空。

用法：
  python tools/clean_fp_conflicts.py            # 预览，只算不动库
  python tools/clean_fp_conflicts.py --apply    # 执行（先导出 CSV 留档）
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


def conn():
    c = sqlite3.connect(DB, timeout=60)
    c.row_factory = sqlite3.Row
    return c


def build_conflicts(c):
    rows = c.execute("""SELECT id, stem, answer, qtype, options, resource_id
                        FROM questions
                        WHERE has_answer=1 AND COALESCE(answer,'')<>''
                        AND length(stem)>8 AND length(answer)<=200""").fetchall()
    groups = defaultdict(list)
    for r in rows:
        k, ln = fp(r['stem'])
        if len(k) < 12:
            continue
        opt = opt_key(r['options']) if (r['qtype'] or '') in ('choice', 'multi') else ''
        groups[(k, ln // 8, r['qtype'] or '', opt)].append(r)
    conflicts = []
    for key, g in groups.items():
        if len(g) < 2:
            continue
        answers = set((x['answer'] or '').strip() for x in g)
        if len(answers) > 1:
            conflicts.append((key, g, answers))
    return rows, groups, conflicts


def main():
    apply_ = '--apply' in sys.argv
    os.makedirs(OUT, exist_ok=True)
    c = conn()

    rows, groups, conflicts = build_conflicts(c)
    n_hit = sum(len(g) for _k, g, _a in conflicts)
    rid_hit = set()
    for _k, g, _a in conflicts:
        for x in g:
            rid_hit.add(x['resource_id'])
    print('有答案题 %d 道，组成 %d 个指纹组' % (len(rows), len(groups)))
    print('答案互相矛盾的组 %d 个，涉及 %d 道题、%d 张卷' % (len(conflicts), n_hit, len(rid_hit)))

    # 影响面：这些卷清空后会剩多少可判分题（一次聚合拿到所有卷的现状）
    print('\n影响面预估（按卷统计清空后剩余可判分题）')
    per_rid = defaultdict(int)
    for _k, g, _a in conflicts:
        for x in g:
            per_rid[x['resource_id']] += 1
    cur = {}
    allids = list(per_rid.keys())
    for i in range(0, len(allids), 400):
        chunk = allids[i:i + 400]
        ph = ','.join('?' * len(chunk))
        for row in c.execute("""SELECT resource_id, COUNT(*) n FROM questions
                                WHERE resource_id IN (%s) AND has_answer=1
                                AND COALESCE(opts_bad,0)=0 GROUP BY resource_id""" % ph, chunk):
            cur[row[0]] = row[1]
    drop_to_zero = drop_below3 = 0
    for rid, n_clear in per_rid.items():
        left = cur.get(rid, 0) - n_clear
        if left <= 0:
            drop_to_zero += 1
        elif left < 3:
            drop_below3 += 1
    print('  清空后变成整卷无可判分题：%d 张' % drop_to_zero)
    print('  清空后可判分题不足 3 道（不能开考）：%d 张' % drop_below3)
    print('  其余 %d 张卷仍可正常开考' % (len(per_rid) - drop_to_zero - drop_below3))

    c.close()

    if not apply_:
        print('\n（预览模式，未改库；加 --apply 执行）')
        return 0

    stamp = time.strftime('%Y%m%d%H%M%S')
    path = os.path.join(OUT, '错填答案清除_%s.csv' % stamp)
    seen = set()
    with open(path, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['question_id', 'resource_id', 'qtype', '原答案', '组内答案', '组内题数', '题干前60字'])
        for key, g, answers in conflicts:
            for x in g:
                if x['id'] in seen:
                    continue
                seen.add(x['id'])
                w.writerow([x['id'], x['resource_id'], x['qtype'], x['answer'],
                            ' / '.join(sorted(answers))[:60], len(g),
                            (x['stem'] or '')[:60]])
    print('\n留档 %s（%d 条，含原答案，可回滚）' % (os.path.basename(path), len(seen)))

    c = conn()
    ids = list(seen)
    t0 = time.time()
    for i in range(0, len(ids), 500):
        chunk = ids[i:i + 500]
        ph = ','.join('?' * len(chunk))
        c.execute('UPDATE questions SET answer=NULL, has_answer=0 WHERE id IN (%s)' % ph, chunk)
    print('已清空 %d 道题的答案（%.1fs）' % (len(ids), time.time() - t0))

    # 受影响卷的 answer_count 重算：一次聚合算好，再按主键批量写
    # （逐卷跑 UPDATE+子查询会退化成全表扫描，一万张卷要跑半小时）
    agg = dict(c.execute("""SELECT resource_id, COUNT(*) FROM questions
                            WHERE has_answer=1 AND COALESCE(opts_bad,0)=0
                            GROUP BY resource_id""").fetchall())
    for rid in per_rid:
        c.execute('UPDATE resources SET answer_count=? WHERE id=?', (agg.get(rid, 0), rid))
    c.commit()
    print('已重算 %d 张卷的可判分题数' % len(per_rid))

    left = c.execute('SELECT COUNT(*) FROM questions WHERE has_answer=1').fetchone()[0]
    left_q = c.execute('SELECT COUNT(*) FROM questions').fetchone()[0]
    openable = c.execute('SELECT COUNT(*) FROM resources WHERE dup_of IS NULL AND answer_count>=3').fetchone()[0]
    print('\n清理后：可判分题 %d / 总题 %d，可开考卷 %d 张' % (left, left_q, openable))
    c.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
