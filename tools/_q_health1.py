# -*- coding: utf-8 -*-
u"""新维度体检：答案不在选项 / 图片文件缺失 / 题干过短 / 选项不足"""
import sqlite3, json, os, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
DB = r'E:\jin\netclass\data\app.db'
MEDIA = r'E:\jin\netclass\data\media'
c = sqlite3.connect(DB, timeout=60)
c.row_factory = sqlite3.Row
q = lambda s: c.execute(s).fetchone()[0]

print(u'题型分布（在池）：')
for r in c.execute('SELECT qtype,count(*) n FROM questions WHERE pickable=1 GROUP BY qtype ORDER BY n DESC'):
    print(u'  %-8s %d' % (r['qtype'], r['n']))

print(u'\noptions 样例：')
for r in c.execute("SELECT id,qtype,options,answer FROM questions WHERE pickable=1 AND qtype='choice' AND options IS NOT NULL AND options!='' LIMIT 3"):
    print(u'  #%s qtype=%s ans=%r opt=%s' % (r['id'], r['qtype'], r['answer'], (r['options'] or '')[:150]))

print(u'\n计数：')
print(u'  在池单选 choice           ', q("SELECT count(*) FROM questions WHERE pickable=1 AND qtype='choice'"))
print(u'  choice 但 options 空      ', q("SELECT count(*) FROM questions WHERE pickable=1 AND qtype='choice' AND (options IS NULL OR options IN ('','{}','[]','null'))"))
print(u'  题干 <10 字               ', q("SELECT count(*) FROM questions WHERE pickable=1 AND LENGTH(TRIM(stem))<10"))
print(u'  题干空                    ', q("SELECT count(*) FROM questions WHERE pickable=1 AND (stem IS NULL OR TRIM(stem)='')"))
print(u'  有图标记                  ', q("SELECT count(*) FROM questions WHERE pickable=1 AND stem LIKE '%【IMG:%'"))
