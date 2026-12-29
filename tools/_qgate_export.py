# -*- coding: utf-8 -*-
"""把 quality_flags 导成清单 CSV，并按 flag 抽样渲染页面（看命中是否真是坏题）"""
import csv
import os
import sqlite3

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export'
TS = '20261208'

SEV = {1: 'block', 2: 'warn'}


def main():
    c = sqlite3.connect(DB, timeout=120)
    c.row_factory = sqlite3.Row
    rows = c.execute("""
        SELECT f.flag, f.sev, f.qid, f.rid, f.detail, q.pickable, r.name, r.subject, r.stage, r.grade,
               substr(replace(q.stem, char(10), ' '), 1, 80) st
        FROM quality_flags f
        JOIN questions q ON q.id = f.qid
        JOIN resources r ON r.id = f.rid
        WHERE f.active = 1
        ORDER BY f.flag, q.pickable DESC, f.qid
    """).fetchall()
    print('总标记 %d' % len(rows))

    # 一份总表
    fp = os.path.join(OUT, '质量闸_命中清单_%s.csv' % TS)
    with open(fp, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['命中项', '级别', '题id', '卷id', '详情', '在组卷池', '卷名', '学科', '学段', '年级', '题干摘要'])
        for r in rows:
            w.writerow([r['flag'], SEV.get(r['sev']), r['qid'], r['rid'], r['detail'],
                        'Y' if r['pickable'] == 1 else 'N', r['name'], r['subject'],
                        r['stage'], r['grade'], r['st']])
    print('总表 -> %s（%d 行）' % (fp, len(rows)))

    # 每个 flag 单独一份，便于分派处置
    by = {}
    for r in rows:
        by.setdefault(r['flag'], []).append(r)
    for flag, v in by.items():
        fp = os.path.join(OUT, '质量闸_%s_%s.csv' % (flag, TS))
        with open(fp, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f)
            w.writerow(['题id', '卷id', '级别', '详情', '在组卷池', '卷名', '学科', '学段', '年级', '题干摘要'])
            for r in v:
                w.writerow([r['qid'], r['rid'], SEV.get(r['sev']), r['detail'],
                            'Y' if r['pickable'] == 1 else 'N', r['name'], r['subject'],
                            r['stage'], r['grade'], r['st']])
        print('  %-20s %5d 行（在池 %d）-> %s' % (
            flag, len(v), sum(1 for x in v if x['pickable'] == 1), os.path.basename(fp)))
    c.close()


if __name__ == '__main__':
    main()
