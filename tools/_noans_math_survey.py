# -*- coding: utf-8 -*-
"""调研：库内「无答案」数学卷有多少、是否扫描件、候选 30 卷"""
import sqlite3, collections
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row

print('parse_status 分布（数学）:')
for r in con.execute("""SELECT parse_status, COUNT(*) c FROM resources
                        WHERE subject LIKE '%数学%' GROUP BY parse_status ORDER BY c DESC"""):
    print('  %-12s %d' % (r['parse_status'], r['c']))

print('\nsrc_noans=1 数学卷:', con.execute(
    "SELECT COUNT(*) FROM resources WHERE subject LIKE '%数学%' AND src_noans=1").fetchone()[0])

print('\n候选（parse_status=noanswer 且数学，且有题/或有文本）:')
rows = con.execute("""SELECT id, name, ext, grade, text_len, question_count, answer_count, path
                      FROM resources
                      WHERE subject LIKE '%数学%' AND parse_status='noanswer'
                      ORDER BY id""").fetchall()
print('总数', len(rows))
for r in rows[:12]:
    print('  %s p%d %s g=%s txt=%s q=%s a=%s %r' % (r['id'], 0, r['ext'], r['grade'],
          r['text_len'], r['question_count'], r['answer_count'], (r['name'] or '')[:48]))

# 扫描件特征：text_len 很小但页数多
print('\ntext_len<200 的数学卷（疑似扫描件）:',
      con.execute("SELECT COUNT(*) FROM resources WHERE subject LIKE '%数学%' AND text_len<200").fetchone()[0])
print('其中 parse_status:')
for r in con.execute("""SELECT parse_status, COUNT(*) c FROM resources
                        WHERE subject LIKE '%数学%' AND text_len<200
                        GROUP BY parse_status ORDER BY c DESC"""):
    print('  %-12s %d' % (r['parse_status'], r['c']))
print('\n年级分布（noanswer 数学）:')
for r in con.execute("""SELECT grade, COUNT(*) c FROM resources
                        WHERE subject LIKE '%数学%' AND parse_status='noanswer'
                        GROUP BY grade ORDER BY c DESC"""):
    print('  %-8s %d' % (r['grade'], r['c']))
