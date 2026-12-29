# -*- coding: utf-8 -*-
import csv, collections, re
p = r'E:\jin\netclass\data\export\R06_题干图含答案_20261210.csv'
rows = list(csv.DictReader(open(p, encoding='utf-8-sig')))
KW_A = ('解析', '详解', '故答案为', '【答案】', '正确答案', '分析', '解：', '答：')
st = collections.Counter()
for r in rows:
    t = r['OCR片段'] or ''
    if any(k in t for k in KW_A):
        st['答案/解析块混入题干图'] += 1
    elif any(k in t for k in ('须知', '考生', '答题纸', '密封')):
        st['试卷说明/答题纸块'] += 1
    elif any(k in t for k in ('如图', '图示', '所示', '请画', '画出')):
        st['图形题红笔答案'] += 1
    else:
        st['其他待目视'] += 1
print(dict(st), '总', len(rows))
print('涉及卷', len({r['卷id'] for r in rows}))
