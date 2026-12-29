# -*- coding: utf-8 -*-
"""A 类精确化：fill/choice/judge 的长答案（混入解析）量化"""
import sqlite3, re
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
BASE = ("SELECT COUNT(*) FROM questions WHERE qtype IN ('fill','choice','judge') AND has_answer=1 "
        "AND LENGTH(answer)>18 AND (answer LIKE '%故答案%' OR answer LIKE '%解析%' OR answer LIKE '%解：%' "
        "OR answer LIKE '%根据%' OR answer LIKE '%本题%' OR answer LIKE '%答：%')")
n = c.execute(BASE).fetchone()[0]
print('fill/choice/judge 长答案混解析 %d 题' % n)
B2 = BASE.replace('COUNT(*)', 'COUNT(DISTINCT resource_id)')
print('涉及卷 %d 份' % c.execute(B2).fetchone()[0])
print('\n样例 8 条:')
for r in c.execute(BASE.replace('COUNT(*)', 'id,resource_id,qtype,answer') + ' LIMIT 8'):
    print('  #%s rid=%s %s | %s' % r)
# 含"故答案为"可安全截断的子集
C = ("SELECT COUNT(*) FROM questions WHERE qtype IN ('fill','choice','judge') AND has_answer=1 "
     "AND LENGTH(answer)>18 AND (answer LIKE '%故答案为%' OR answer LIKE '%故答案为：%')")
print('\n其中答案里带「故答案为」可截断 %d 题' % c.execute(C).fetchone()[0])
