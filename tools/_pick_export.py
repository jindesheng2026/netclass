# -*- coding: utf-8 -*-
"""导出本次出池明细，便于人工抽查"""
import csv
import os
import sqlite3

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\出池清单_20261208.csv'

c = sqlite3.connect(DB, timeout=120)
c.row_factory = sqlite3.Row
rows = c.execute("""SELECT q.id qid, q.resource_id rid, q.seq, q.qtype,
                           r.name, r.subject, r.stage, r.grade,
                           q.stem, q.answer,
                           (SELECT GROUP_CONCAT(f.flag) FROM quality_flags f
                            WHERE f.qid=q.id AND f.active=1 AND f.sev=1) flags,
                           (SELECT f2.detail FROM quality_flags f2 WHERE f2.qid=q.id AND f2.sev=1 LIMIT 1) detail
                    FROM _pick_bak b JOIN questions q ON q.id=b.id
                    LEFT JOIN resources r ON r.id=q.resource_id
                    ORDER BY q.resource_id, q.seq""").fetchall()
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', '卷内序号', '题型', '卷名', '学科', '学段', '年级',
                '出池原因', '详情', '题干摘要', '答案摘要'])
    for r in rows:
        w.writerow([r['qid'], r['rid'], r['seq'], r['qtype'], r['name'], r['subject'],
                    r['stage'], r['grade'], r['flags'], r['detail'],
                    (r['stem'] or '').replace('\n', ' ')[:80],
                    (r['answer'] or '').replace('\n', ' ')[:60]])
print('写出 %s，%d 行' % (OUT, len(rows)))
