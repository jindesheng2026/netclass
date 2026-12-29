# -*- coding: utf-8 -*-
r"""render_page.py —— 渲染指定卷的若干页
用法: python tools\render_page.py <卷id> <页码,逗号分隔> [dpi]
"""
import sys, os, sqlite3
sys.stderr = open(os.devnull, 'w')
import pymupdf

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export'
rid = int(sys.argv[1])
pages = [int(x) for x in sys.argv[2].split(',')]
dpi = int(sys.argv[3]) if len(sys.argv) > 3 else 170

c = sqlite3.connect(DB)
r = c.execute('select name, path, ext from resources where id=?', (rid,)).fetchone()
print('卷%d %s' % (rid, r[0]))
if not r[1] or not os.path.exists(r[1]):
    print('文件不存在:', r[1]); sys.exit()
doc = pymupdf.open(r[1])
print('页数', doc.page_count)
for p in pages:
    if p < 1 or p > doc.page_count:
        print('  第%d页越界' % p); continue
    pg = doc[p - 1]
    fn = os.path.join(OUT, '_p%d_%d.png' % (rid, p))
    pg.get_pixmap(dpi=dpi).save(fn)
    print('  ->', fn, '%.0f KB' % (os.path.getsize(fn) / 1024))
    # 同时打印这页文本首尾，便于对位
    t = (pg.get_text('text') or '').strip().replace('\n', ' | ')
    print('     文本: %s' % t[:200])
doc.close()
c.close()
