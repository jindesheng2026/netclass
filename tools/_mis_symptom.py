# -*- coding: utf-8 -*-
"""找「答案像解答题、题型却是填空/选择」的错位症状，估算全库量级"""
import sqlite3, collections
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row

q1 = """SELECT COUNT(*) FROM questions
        WHERE qtype IN ('fill','choice') AND pickable=1
          AND answer IS NOT NULL AND length(answer)>25
          AND (answer LIKE '%（1）%' AND answer LIKE '%（2）%')"""
n1 = con.execute(q1).fetchone()[0]
print('填/选 但答案含（1）（2）且 >25 字:', n1)

q2 = """SELECT COUNT(*) FROM questions
        WHERE qtype IN ('fill','choice') AND pickable=1
          AND analysis LIKE '%【分析】%' AND analysis LIKE '%【详解】%'"""
print('填/选 但解析里同时有【分析】【详解】:', con.execute(q2).fetchone()[0])

print('\n样例：')
for r in con.execute(q1 + ' LIMIT 8'):
    q = con.execute('SELECT id,seq,qtype,stem,answer,resource_id FROM questions ORDER BY RANDOM() LIMIT 1').fetchone()
for r in con.execute("""SELECT id, resource_id, seq, qtype, stem, answer FROM questions
        WHERE qtype='fill' AND pickable=1 AND length(answer)>25
          AND answer LIKE '%（1）%' AND answer LIKE '%（2）%' LIMIT 8"""):
    print('\n#%s rid%s seq%s %s' % (r[0], r[1], r[2], r[3]))
    print('  题干:', (r[4] or '')[:60].replace('\n', ' '))
    print('  答案:', (r[5] or '')[:90].replace('\n', ' '))

# 按卷聚合，看有多少卷是「整卷大面积」
rows = con.execute("""SELECT resource_id, COUNT(*) c FROM questions
        WHERE qtype IN ('fill','choice') AND pickable=1 AND length(answer)>25
          AND answer LIKE '%（1）%' AND answer LIKE '%（2）%'
        GROUP BY resource_id HAVING c>=3 ORDER BY c DESC LIMIT 15""").fetchall()
print('\n按卷（≥3 题）前 15:', [(x[0], x[1]) for x in rows])
