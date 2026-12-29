# -*- coding: utf-8 -*-
"""53644 原 PDF：文本层情况 + 有没有答案区 + 21 条缺答案题能否回原文定位"""
import sqlite3, pymupdf, re

con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
p = con.execute('SELECT path FROM resources WHERE id=53644').fetchone()['path']
doc = pymupdf.open(p)
print('页数', len(doc))
charcnt = [len(pg.get_text()) for pg in doc]
print('每页字数：前10', charcnt[:10], '后10', charcnt[-10:])
print('空页数', sum(1 for c in charcnt if c < 20), '/', len(doc))

txt = []
for i, pg in enumerate(doc):
    txt.append((i, pg.get_text()))

# 找答案区
print('\n=== 含「答案」的行（前 30）===')
n = 0
for i, t in txt:
    for line in t.split('\n'):
        if '答案' in line and len(line) < 40:
            print('  p%-3d %r' % (i, line.strip()))
            n += 1
            if n > 30:
                break
    if n > 30:
        break

# 21 条缺答案题的关键片段
keys = ['0.4x', '1995x', '6/5×', '11/2', '0.2x', '3x－1.1', '先化简']
print('\n=== 关键片段在 PDF 的出现页 ===')
for k in keys:
    hits = [i for i, t in txt if k.replace('×', '×') in t]
    print('  %-10s → 页 %s' % (k, hits[:12]))
doc.close()
