# -*- coding: utf-8 -*-
"""D440 粗扫：分数片段残尾 + 填空题尾形态"""
import re
import sqlite3

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

pats = {
    'a': re.compile(u'(?:\\(\\d+\\)/\\(?\\d+\\()$'),
    'b': re.compile(u'[（(]\\d+[）)]/[（(]?\\d+[）)]?$'),
    'c': re.compile(u'\\)/\\($'),
}
cnt = {k: 0 for k in pats}
samples = {k: [] for k in pats}
for r in cur.execute("select id,qtype,stem,answer,has_answer from questions where (stem like '%/%' or stem like '%／%')"):
    s = r['stem'].rstrip()
    for k, p in pats.items():
        if p.search(s):
            cnt[k] += 1
            if len(samples[k]) < 12:
                samples[k].append((r['id'], r['qtype'], s[-70:], (r['answer'] or '')[:40]))
for k in pats:
    print('=== pattern', k, cnt[k])
    for it in samples[k]:
        print('  #%s %s 尾=%r ans=%r' % it)

# 填空题：题干结尾无句末标点/无空位
tot = 0
noend = 0
for r in cur.execute("select id,stem from questions where qtype='fill' and pickable=1"):
    tot += 1
    s = r['stem'].rstrip()
    if s and not re.search(u'[．。_＿？?）)]$', s) and s[-1] not in u'℃°%':
        noend += 1
print('在池填空题 %d，尾部无标点/无空位 %d' % (tot, noend))
con.close()
