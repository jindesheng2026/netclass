# -*- coding: utf-8 -*-
import sqlite3, os, re, csv, collections
DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB)
cur = c.cursor()
print('questions 行数', cur.execute('select count(*) from questions').fetchone()[0])
print('resources 行数', cur.execute('select count(*) from resources').fetchone()[0])
print('有题卷数', cur.execute('select count(distinct resource_id) from questions').fetchone()[0])

p = r'E:\jin\同源重复卷_20261209.csv'
if os.path.exists(p):
    rows = list(csv.reader(open(p, encoding='utf-8-sig')))
    print('\n46卷清单 表头', rows[0][:8], '共', len(rows) - 1, '行')
    for r in rows[1:4]:
        print('  ', r[:8])

# 卷名归一化后重复
rows = cur.execute("select id,name,path,question_count from resources where question_count>0").fetchall()
def norm(n):
    n = re.sub(r'[\s_\-()（）【】\[\]·]', '', n or '')
    n = re.sub(r'\.(docx?|pdf|txt)$', '', n, flags=re.I)
    return n.lower()
grp = collections.Counter(norm(n) for _, n, _, _ in rows)
dup = [k for k, v in grp.items() if v > 1]
print('\n卷名归一化重复组', len(dup), '涉及卷', sum(grp[k] for k in dup))
for k in dup[:5]:
    print('  ', k, grp[k])
