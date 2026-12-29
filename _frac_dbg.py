# -*- coding: utf-8 -*-
u"""诊断 _rows_rich 在 739754 p2 的 token 与分数线"""
import sys, collections
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'E:\jin\netclass')
import pdfplumber, textkit

p = r'E:\BaiduNetdiskDownload'  # 用库路径
import sqlite3
c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
path = c.execute('SELECT path FROM resources WHERE id=739754').fetchone()['path']
with pdfplumber.open(path) as pdf:
    page = pdf.pages[1]
    textkit.script_mark_page(page)
    chars = [c2 for c2 in page.chars if c2['text'].strip()]
    body = collections.Counter(round(c2['size'], 1) for c2 in chars).most_common(1)[0][0]
    print(u'body=%.1f 字符数=%d' % (body, len(chars)))
    # 找含 8 的行区域：打印 x 在 200-420 之间、top 在 60-120 的字符
    for ch in chars:
        if u'8' == ch['text'] or u'x' == ch['text'] or u'𝑥' == ch['text']:
            print(u'%r x0=%.1f top=%.1f bot=%.1f b=%.1f sz=%.1f' %
                  (ch['text'], ch['x0'], ch['top'], ch['bottom'], (ch.get('matrix') or (0,0,0,0,0,0))[5], ch['size']))
    print(u'\n分数线（水平线/矩形）：')
    for l in page.lines:
        if abs(l['top'] - l['bottom']) < 1.5 and abs(l['x1'] - l['x0']) > 2:
            print(u'  line y=%.1f x=%.1f..%.1f' % ((l['top'] + l['bottom']) / 2, l['x0'], l['x1']))
    for r in page.rects:
        if r['height'] < 3 and r['width'] > 2:
            print(u'  rect y=%.1f x=%.1f..%.1f' % ((r['top'] + r['bottom']) / 2, r['x0'], r['x1']))
    print(u'\nrich 输出前 12 行：')
    for t in textkit._rows_rich(page)[:12]:
        print(u'  |', t[0][:110])
