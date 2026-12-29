# -*- coding: utf-8 -*-
"""入库后的题干里还有没有私用区字符（决定是「改代码重解析」还是「直接改库」）"""
import sqlite3, re
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
PUA = re.compile(r'[\ue000-\uf8ff]')
print('53644 题干/答案里 PUA 残留：')
n = 0
for r in con.execute('SELECT id, seq, stem, answer FROM questions WHERE resource_id=53644'):
    a = PUA.findall(r[2] or '') + PUA.findall(r[3] or '')
    if a:
        n += 1
        if n <= 3:
            print('   seq%-4d %r' % (r[1], (r[2] or '')[:40]))
print('   合计', n, '题 / 893')
print('\n全库抽样 5 万条：')
tot = 0
for r in con.execute('SELECT stem FROM questions LIMIT 50000'):
    if PUA.search(r[0] or ''):
        tot += 1
print('   含 PUA 的', tot, '/ 50000')
print('\n题干里出现「√」正字形的题数（抽样 5 万）：')
v = 0
for r in con.execute('SELECT stem FROM questions LIMIT 50000'):
    if '√' in (r[0] or ''):
        v += 1
print('   ', v)
