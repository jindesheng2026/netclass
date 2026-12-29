# -*- coding: utf-8 -*-
"""D439 scan2: 装饰行形态归纳"""
import re
import sqlite3
import collections

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

# 1) 👉 之后有没有图（判断能否整段砍到尾）
n_after_img = 0
n_arrow = 0
tails = collections.Counter()
for r in cur.execute("select id,stem from questions where stem like '%👉%'"):
    n_arrow += 1
    s = r['stem']
    i = s.find(u'👉')
    tail = s[i:i + 60].replace('\n', ' ')
    if u'【IMG' in s[i:] or u'【FIG' in s[i:]:
        n_after_img += 1
    tails[re.sub(u'[0-9０-９]+', 'N', tail)[:32]] += 1
print('👉 题干 %d，其中 👉 之后仍带图 %d' % (n_arrow, n_after_img))
print('👉 尾部形态 top12：')
for k, v in tails.most_common(12):
    print('  %3d  %s' % (v, k))

# 2) （学生版）/（解析版） 前 24 字的形态
print('\n（学生版）/（解析版） 前文形态 top20：')
forms = collections.Counter()
for r in cur.execute("select stem from questions where stem like '%（学生版）%' or stem like '%（解析版）%'"):
    s = r['stem']
    for m in re.finditer(u'（学生版）|（解析版）', s):
        pre = s[max(0, m.start() - 26):m.end()].replace('\n', ' ')
        forms[re.sub(u'[0-9０-９]+', 'N', pre)] += 1
for k, v in forms.most_common(20):
    print('  %4d  %s' % (v, k))
con.close()
