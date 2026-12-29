# -*- coding: utf-8 -*-
"""答案字段体检：现有"有答案"的题，答案本身干不干净"""
import re
import sqlite3
import sys

DB = 'data/app.db'
c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

tot = c.execute('SELECT COUNT(*) FROM questions WHERE has_answer=1').fetchone()[0]
print('有答案题 %d 道，答案字段体检：' % tot)

checks = [
    ('空答案但标记有答案',
     "SELECT COUNT(*) FROM questions WHERE has_answer=1 AND COALESCE(TRIM(answer),'')=''"),
    ('含【答案】标记',
     "SELECT COUNT(*) FROM questions WHERE has_answer=1 AND answer LIKE '%【答案】%'"),
    ('含【分析】/【解析】/【详解】',
     "SELECT COUNT(*) FROM questions WHERE has_answer=1 AND (answer LIKE '%【分析】%'"
     " OR answer LIKE '%【解析】%' OR answer LIKE '%【详解】%')"),
    ('含【】任意标记',
     "SELECT COUNT(*) FROM questions WHERE has_answer=1 AND answer LIKE '%【%】%'"),
    ('以题号开头且<60字',
     "SELECT COUNT(*) FROM questions WHERE has_answer=1 AND length(answer)<60"
     " AND (answer LIKE '1%' OR answer LIKE '2%' OR answer LIKE '3%') AND answer LIKE '%.%'"),
    ('长度>40 字',
     'SELECT COUNT(*) FROM questions WHERE has_answer=1 AND length(answer)>40'),
    ('长度>100 字',
     'SELECT COUNT(*) FROM questions WHERE has_answer=1 AND length(answer)>100'),
    ('选择题答案不是纯A-D',
     "SELECT COUNT(*) FROM questions WHERE has_answer=1 AND qtype IN ('choice','multi')"
     " AND NOT (answer GLOB '[ABCD]*' AND length(answer)<=6)"),
    ('选择题答案长度>6',
     "SELECT COUNT(*) FROM questions WHERE has_answer=1 AND qtype IN ('choice','multi')"
     ' AND length(answer)>6'),
]
for name, sql in checks:
    try:
        n = c.execute(sql).fetchone()[0]
    except Exception as e:
        n = -1
        print('   [err] %s %s' % (name, e))
    print('  %-26s %7d  (%5.1f%%)' % (name, n, 100.0 * n / tot if tot else 0))

print('\n含【答案】的 8 个样例：')
for r in c.execute("SELECT id, qtype, answer FROM questions WHERE has_answer=1"
                   " AND answer LIKE '%【答案】%' LIMIT 8"):
    print('  #%s %s %s' % (r['id'], r['qtype'], re.sub(r'\s+', ' ', r['answer'])[:90]))

print('\n选择题脏答案样例：')
for r in c.execute("SELECT id, answer FROM questions WHERE has_answer=1"
                   " AND qtype IN ('choice','multi') AND length(answer)>6 LIMIT 6"):
    print('  #%s %s' % (r['id'], re.sub(r'\s+', ' ', r['answer'])[:90]))

c.close()
