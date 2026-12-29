# -*- coding: utf-8 -*-
"""出池那批到底是不是纯垃圾：看 answer/analysis/图"""
import sqlite3, re
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
c.row_factory = sqlite3.Row
rows = c.execute("SELECT qid,old_stem,old_answer,old_analysis FROM _r05_bak_20261210 WHERE action='unpool'").fetchall()
n = len(rows)
has_ans = sum(1 for r in rows if (r['old_answer'] or '').strip())
has_ana = sum(1 for r in rows if len((r['old_analysis'] or '').strip()) > 20)
has_img = sum(1 for r in rows if '【IMG:' in (r['old_stem'] or '') or '【IMG:' in (r['old_analysis'] or ''))
print('出池 %d 题；有答案 %d；有解析(>20字) %d；带图 %d' % (n, has_ans, has_ana, has_img))
print('\n带图或有解析的样例：')
for r in rows:
    if '【IMG:' in (r['old_stem'] or '') or len((r['old_analysis'] or '').strip()) > 20 or (r['old_answer'] or '').strip():
        print('\n#%d\n  题干:%s\n  答案:%s\n  解析:%s' % (r['qid'], (r['old_stem'] or '')[:80],
              (r['old_answer'] or '(空)')[:40], (r['old_analysis'] or '(空)')[:60]))
c.close()
