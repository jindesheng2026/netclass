# -*- coding: utf-8 -*-
import sqlite3, statistics
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
print('PDF 数学卷的 text_len 分布：')
for r in con.execute("""SELECT
   CASE WHEN text_len=0 THEN '0'
        WHEN text_len<200 THEN '<200'
        WHEN text_len<1000 THEN '200-1k'
        WHEN text_len<5000 THEN '1k-5k'
        ELSE '>=5k' END AS b, COUNT(*) c
   FROM resources WHERE subject LIKE '%数学%' AND ext='.pdf' GROUP BY b"""):
    print('  %-8s %d' % (r['b'], r['c']))

print('\n几卷 PDF（text_len=0 的）:')
for r in con.execute("""SELECT id,name,text_len,question_count,answer_count,parse_status
                        FROM resources WHERE subject LIKE '%数学%' AND ext='.pdf' AND text_len=0
                        LIMIT 8"""):
    print(' ', r['id'], r['parse_status'], r['text_len'], r['question_count'], (r['name'] or '')[:50])
