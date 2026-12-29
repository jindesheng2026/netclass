# -*- coding: utf-8 -*-
"""R05 出池批再分：纯垃圾 vs 题干丢失(解析/答案还在)
纯垃圾：题干须知 + 无答案 + 解析≤20字 + 无图  → 物理删除
题干丢失：有答案/有解析/带图  → 保留、不组卷、进待重解析清单
"""
import sqlite3, re, csv, os, time
DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\R05_题干丢失待重解析_20261210.csv'
c = sqlite3.connect(DB, timeout=180)
c.row_factory = sqlite3.Row
rows = c.execute("SELECT qid,rid,old_stem,old_answer,old_analysis FROM _r05_bak_20261210 WHERE action='unpool'").fetchall()
garbage, lost = [], []
for r in rows:
    ans = (r['old_answer'] or '').strip()
    ana = (r['old_analysis'] or '').strip()
    img = '【IMG:' in (r['old_stem'] or '') or '【IMG:' in ana
    if not ans and len(ana) <= 20 and not img:
        garbage.append(r)
    else:
        lost.append(r)
print('纯垃圾 %d，题干丢失(有料) %d' % (len(garbage), len(lost)))

# 删纯垃圾
for r in garbage:
    c.execute("DELETE FROM questions WHERE id=?", (r['qid'],))
c.execute("UPDATE _r05_bak_20261210 SET action='delete' WHERE action='unpool'")
c.commit()
print('已删除 %d 题' % len(garbage))

with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['题目ID', '卷ID', '现题干(须知)', '答案', '解析前80字'])
    for r in lost:
        w.writerow([r['qid'], r['rid'], (r['old_stem'] or '')[:100].replace('\n', ' '),
                    (r['old_answer'] or '')[:60].replace('\n', ' '),
                    (r['old_analysis'] or '')[:80].replace('\n', ' ')])
print('清单 →', OUT, '(%d 行)' % len(lost))
print('备份表统计：', dict(c.execute("SELECT action, COUNT(*) FROM _r05_bak_20261210 GROUP BY action").fetchall()))
c.close()
