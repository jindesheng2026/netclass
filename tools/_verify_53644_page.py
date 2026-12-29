# -*- coding: utf-8 -*-
"""页面验收：/paper/53644 是否显示补上的答案、是否提示题干残缺"""
import re, sys
sys.path.insert(0, r'E:\jin\netclass')
import app as A

c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 2
r = c.get('/paper/53644')
html = r.get_data(as_text=True)
print('状态', r.status_code, '长度', len(html))

# 补答案的 4 题 seq
import sqlite3
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
fs = con.execute("""SELECT id, seq, answer FROM questions
                    WHERE resource_id=53644 AND seq IN (51,126,207,238)""").fetchall()
print('补答案题:', [(x['seq'], x['answer']) for x in fs])
for x in fs:
    i = html.find('Q%d.' % x['seq'])
    if i < 0:
        i = html.find('>%d.' % x['seq'])
    seg = html[i:i + 400].replace('\n', ' ') if i >= 0 else '（未定位）'
    print('  seq%-4d 出现=%s' % (x['seq'], i >= 0))
print('\n关键字检查:')
for kw in ['答案待补', '待补答案', '解析不可用', '题干', 'OCR']:
    print('  %-8s %d 次' % (kw, html.count(kw)))
# 抽一行看某补答案题的实际渲染
i = html.find('答案')
print('\n第一处「答案」上下文:', html[max(0, i - 80):i + 120].replace('\n', ' '))
