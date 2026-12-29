# -*- coding: utf-8 -*-
"""53640 标答案卷前的现状体检"""
import sqlite3
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
r = con.execute('SELECT * FROM resources WHERE id=53640').fetchone()
print('=== resources 53640 ===')
for k in ('id', 'name', 'path', 'stage', 'grade', 'subject', 'edition', 'parse_status',
          'question_count', 'answer_count', 'is_exam', 'is_calc', 'src_noans', 'quality',
          'dup_of', 'internal_only'):
    try:
        print('  %-14s %r' % (k, r[k]))
    except Exception as e:
        print('  %-14s <无此列>' % k)
print('\n=== 题目状态 ===')
print('  题数', con.execute('SELECT COUNT(*) FROM questions WHERE resource_id=53640').fetchone()[0])
print('  pickable=1 的', con.execute('SELECT COUNT(*) FROM questions WHERE resource_id=53640 AND pickable=1').fetchone()[0])
print('  has_answer=1 的', con.execute('SELECT COUNT(*) FROM questions WHERE resource_id=53640 AND has_answer=1').fetchone()[0])
print('\n=== parse_status 全库取值（前 12） ===')
for x in con.execute('SELECT parse_status, COUNT(*) c FROM resources GROUP BY parse_status ORDER BY c DESC LIMIT 12'):
    print('  %-14r %d' % (x['parse_status'], x['c']))
print('\n=== 库里已有的卷级 flag（前 12） ===')
for x in con.execute("""SELECT flag, COUNT(*) c FROM quality_flags WHERE active=1
                        GROUP BY flag ORDER BY c DESC LIMIT 12"""):
    print('  %-22r %d' % (x['flag'], x['c']))
print('\n=== 53640 现有 flag ===')
for x in con.execute('SELECT flag,sev,detail FROM quality_flags WHERE rid=53640'):
    print('  ', dict(x))
