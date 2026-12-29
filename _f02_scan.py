# -*- coding: utf-8 -*-
"""D439 scan1: 题干/解析里混入卷面装饰行（👉题型 / 册名（学生版） / 测试 专题）"""
import re
import sqlite3
import collections

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

PATS = collections.OrderedDict([
    ('arrow', u'👉'),
    ('stud', u'（学生版）'),
    ('teach', u'（教师版）'),
    ('ana', u'（解析版）'),
    ('test', u'测试'),
    ('zt', u'专题'),
    ('jiang', u'第'),
])

for fld in ('stem', 'analysis', 'options', 'answer'):
    print('\n=== 字段 %s ===' % fld)
    for k, p in PATS.items():
        if k in ('test', 'zt', 'jiang'):
            continue
        n = cur.execute('select count(*) from questions where %s like ?' % fld, ('%' + p + '%',)).fetchone()[0]
        print('  %-6s %-8s %d' % (k, p, n))

print('\n--- 题干含「👉」的样本 ---')
for r in cur.execute("select id,stem from questions where stem like '%👉%' limit 12"):
    print(' #%s %s' % (r['id'], r['stem'][-90:].replace('\n', ' ')))
print('\n--- 题干含「（学生版）」的样本 ---')
for r in cur.execute("select id,stem from questions where stem like '%（学生版）%' limit 12"):
    print(' #%s %s' % (r['id'], r['stem'][-90:].replace('\n', ' ')))
print('\n--- 题干含「测试」且含「专题」---')
for r in cur.execute("select id,stem from questions where stem like '%测试%' and stem like '%专题%' limit 10"):
    print(' #%s %s' % (r['id'], r['stem'][-90:].replace('\n', ' ')))
con.close()
