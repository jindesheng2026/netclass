# -*- coding: utf-8 -*-
"""D439 scan3: 看装饰行在题干里的位置与上下文"""
import re
import sqlite3
import collections

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

rows = cur.execute("select id,resource_id,stem from questions where stem like '%（学生版）%' or stem like '%（解析版）%'").fetchall()
print('题数', len(rows))
pos = collections.Counter()
for r in rows:
    s = r['stem']
    m = None
    for m in re.finditer(u'（学生版）|（解析版）', s):
        pass
    if not m:
        continue
    after = len(s) - m.end()
    pos['尾部(<25字)' if after < 25 else '中段'] += 1
print('位置分布', pos.most_common())

print('\n--- 尾部样本 14 条（末尾 130 字）---')
n = 0
for r in rows:
    s = r['stem']
    m = None
    for m in re.finditer(u'（学生版）|（解析版）', s):
        pass
    if m and len(s) - m.end() < 25 and n < 14:
        print(' #%s …%s' % (r['id'], s[-130:].replace('\n', '⏎')))
        n += 1

print('\n--- 中段样本 10 条（装饰行前后 40 字）---')
n = 0
for r in rows:
    s = r['stem']
    m = None
    for m in re.finditer(u'（学生版）|（解析版）', s):
        pass
    if m and len(s) - m.end() >= 25 and n < 10:
        print(' #%s %s' % (r['id'], s[max(0, m.start() - 60):m.end() + 40].replace('\n', '⏎')))
        n += 1

print('\n--- 含多行 \n 的比例 ---')
multi = sum(1 for r in rows if '\n' in (r['stem'] or ''))
print(multi, '/', len(rows))
con.close()
