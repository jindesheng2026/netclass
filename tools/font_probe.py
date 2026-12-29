# -*- coding: utf-8 -*-
r"""font_probe.py —— 看公式被吞的卷用什么字体（Type3 / 自定义编码）"""
import os, sys, collections
sys.stderr = open(os.devnull, 'w')
import pymupdf

DB = r'E:\jin\netclass\data\app.db'
import sqlite3
c = sqlite3.connect(DB)
q = c.execute


def fonts(path, pages=6):
    doc = pymupdf.open(path)
    cnt = collections.Counter()
    for i in range(min(pages, doc.page_count)):
        d = doc[i].get_text('dict')
        for b in d.get('blocks', []):
            for l in b.get('lines', []):
                for s in l.get('spans', []):
                    cnt[(s.get('font') or '?')] += len(s.get('text') or '')
    doc.close()
    return cnt


for rid, label in ((731120, '矢量化'), (737721, '字母丢失'), (738486, '正常'),
                   (738216, '正常'), (27290, '正常'), (738324, '正常')):
    r = q('select name, path from resources where id=?', (rid,)).fetchone()
    if not r or not os.path.exists(r[1]):
        print(rid, '缺失'); continue
    cnt = fonts(r[1])
    tot = sum(cnt.values()) or 1
    print('\n卷%d %s | %s' % (rid, label, (r[0] or '')[:24]))
    for f, n in cnt.most_common(5):
        print('   %-34s %6d 字 %5.1f%%' % (f[:34], n, 100.0 * n / tot))
c.close()
