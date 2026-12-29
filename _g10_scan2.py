# -*- coding: utf-8 -*-
"""D440 精确扫描：A 填空题干尾部被答案截断；B 尾部未闭合分数片段"""
import re
import sqlite3

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

FRAC_TAIL = re.compile(u'[（(]\\s*[-﹣]?\\d+\\s*[）)]\\s*/\\s*[（(]\\s*[-﹣]?\\d+\\s*$')
A_END = re.compile(u'(为|是|面积|值|长|度|数|得|则|求|为多少)[\\s　]*$')

print('--- B 尾部未闭合分数 ---')
b = []
for r in cur.execute("select id,qtype,stem,answer,has_answer from questions where stem like '%/%' and stem like '%(1)%' or stem like '%/%' and stem like '%（1）%'"):
    pass

rows = cur.execute("select id,qtype,stem,answer,has_answer,pickable from questions where (stem like '%/%' or stem like '%／%') and stem like '%)%'").fetchall()
print('参与扫描', len(rows))
b = []
for r in rows:
    s = r['stem'].rstrip()
    m = FRAC_TAIL.search(s)
    if m and s.count(u'（') == s.count(u'）') or False:
        pass
    if m:
        # 括号平衡检查：全角/半角分别对比
        if s.count(u'(') > s.count(u')') or s.count(u'（') > s.count(u'）'):
            b.append((r['id'], r['qtype'], s[-60:], (r['answer'] or '')[:40], r['pickable']))
print('B 命中', len(b))
for it in b[:15]:
    print('  #%s %s 尾=%r ans=%r pick=%s' % it)

print('--- A 填空题干尾部无终止符（在池） ---')
a = []
for r in cur.execute("select id,stem,answer,pickable from questions where qtype='fill' and pickable=1 and has_answer=1"):
    s = r['stem'].rstrip()
    if not s:
        continue
    if A_END.search(s) and s[-1] not in u'．。！？）)_＿%':
        a.append((r['id'], s[-40:], (r['answer'] or '')[:30]))
print('A 命中', len(a))
for it in a[:18]:
    print('  #%s 尾=%r ans=%r' % it)
con.close()
