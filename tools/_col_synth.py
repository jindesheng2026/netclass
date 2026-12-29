# -*- coding: utf-8 -*-
"""D249 自测：合成一张双栏 PDF，验证旧逻辑会穿插、新逻辑按栏序输出"""
import sys
sys.path.insert(0, r'E:\jin\netclass')
import os
import pymupdf
import pdfplumber
import textkit as T

TMP = r'E:\jin\netclass\data\tmp_col.pdf'
doc = pymupdf.open()
p = doc.new_page(width=595, height=842)
left = ['1．下列说法正确的是（   ）', 'A．甲  B．乙  C．丙  D．丁',
        '2．求 x 的值：x+3=7', '3．计算：12×5=',
        '4．下列图形是轴对称的是', '5．若 a>b，则下列成立的是']
right = ['6．化简：(a+b)²-a²', '7．解方程：2x-5=9',
         '8．如图，∠A=30°，求∠B', '9．计算：√16+√9',
         '10．已知函数 f(x)=x²', '11．证明：两直线平行']
for i, s in enumerate(left):
    p.insert_text((60, 120 + i * 40), s, fontname='china-s', fontsize=11)
for i, s in enumerate(right):
    p.insert_text((330, 120 + i * 40), s, fontname='china-s', fontsize=11)
doc.save(TMP)
doc.close()

print('=== 旧逻辑：直接 extract_text_lines（同一水平带左右拼一行）===')
with pdfplumber.open(TMP) as pdf:
    for r in pdf.pages[0].extract_text_lines(x_tolerance=2, y_tolerance=4):
        print('   ', r['text'])

print()
print('=== 新逻辑：_gutter_x + _page_rows ===')
with pdfplumber.open(TMP) as pdf:
    page = pdf.pages[0]
    g = T._gutter_x(page, min_words=10)
    rows, gg = T._page_rows(page, False)
    print('   gutter =', g, ' rows =', len(rows))
    for r in rows:
        print('    [c%d] %s' % (r[3], r[0]))

print()
lines, imgs = T.extract_text_lines(TMP)
print('=== extract_text_lines 全流程（前 14 行 ===')
for x in lines[:14]:
    print('   ', x)
os.remove(TMP)
