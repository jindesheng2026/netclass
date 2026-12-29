# -*- coding: utf-8 -*-
"""诊断 53644：卷面题号锚点全不全、与库内 seq 错位多少"""
import sys, sqlite3, pymupdf
sys.path.insert(0, r'E:\jin\netclass')
import parser

PDF = r'D:\资料库\01 教学资源\计算训练\初一计算训练\计算1000题-初一.pdf'
doc = pymupdf.open(PDF)
blocks = parser._pdf_blocks(doc)
keys = sorted(blocks)
print('锚点块 %d 个，题号 %s..%s，缺号 %d 个' % (
    len(keys), keys[0], keys[-1], (keys[-1] - keys[0] + 1) - len(keys)))
miss = [k for k in range(keys[0], keys[-1] + 1) if k not in blocks]
print('缺号前 30:', miss[:30])

con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
qs = list(con.execute('SELECT seq, stem FROM questions WHERE resource_id=53644 ORDER BY seq'))
print('库内 %d 题' % len(qs))
print('\n按题号直接对：批次 k / 卷面块文本 / 库内 stem')
for k in (1, 20, 100, 400, 631, 668, 669, 700, 893):
    b = blocks.get(k)
    q = next((x for x in qs if x['seq'] == k), None)
    print(' k=%-4s 块=%r' % (k, (b or {}).get('text', '')[:60]))
    print('        库=%r' % ((q['stem'] if q else '') or '')[:60])
