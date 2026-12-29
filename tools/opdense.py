# -*- coding: utf-8 -*-
r"""opdense.py —— 用「运算符/数字」密度判公式是否被吞，先验 5 卷"""
import os, re, sys, sqlite3
sys.stderr = open(os.devnull, 'w')
import pymupdf

DB = r'E:\jin\netclass\data\app.db'
OPS = re.compile(r'[+\-−×÷±≤≥<>＝=]')
DIG = re.compile(r'\d')
c = sqlite3.connect(DB)
q = c.execute

for rid, label in ((731120, '已知矢量化'), (737721, '字母丢失'), (738324, '公式可读'),
                   (738486, '正常(已重建)'), (730190, '物理卷'), (738216, '数学正常'),
                   (27290, '数学正常')):
    r = q('select name, path from resources where id=?', (rid,)).fetchone()
    if not r or not os.path.exists(r[1]):
        print(rid, '缺失'); continue
    doc = pymupdf.open(r[1])
    txt = ''.join((doc[i].get_text('text') or '') for i in range(min(12, doc.page_count)))
    doc.close()
    ops = len(OPS.findall(txt)); digs = len(DIG.findall(txt))
    print('卷%-7d %-12s 字%6d 运算符%4d 数字%5d 比%.3f  %s' % (
        rid, label, len(txt), ops, digs, ops / max(1, digs), (r[0] or '')[:22]))
c.close()
