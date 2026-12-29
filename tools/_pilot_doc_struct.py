# -*- coding: utf-8 -*-
"""试点：看 .doc 转 docx 后的结构（段落 vs 表格），定位「相邻重复」根因"""
import sys, os, sqlite3
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import textkit
import config
from docx import Document

con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row

for rid in (37580, 40040):
    r = con.execute('SELECT id,name,path FROM resources WHERE id=?', (rid,)).fetchone()
    print('\n================ rid %s ================' % rid)
    print(r['name'][:60])
    try:
        dx = textkit.convert_doc(r['path'], config.CACHE_DIR)
    except Exception as e:
        print('  转换失败:', e); continue
    print('  docx:', dx, '%.1f KB' % (os.path.getsize(dx) / 1024))
    d = Document(dx)
    print('  段落 %d，表格 %d' % (len(d.paragraphs), len(d.tables)))
    print('  --- 前 30 个非空段落 ---')
    n = 0
    for p in d.paragraphs:
        t = (p.text or '').strip()
        if not t:
            continue
        print('   P%02d %r' % (n, t[:80]))
        n += 1
        if n >= 30:
            break
    print('  --- 表格概览 ---')
    for i, tb in enumerate(d.tables[:6]):
        print('   表%d: %d 行 × %d 列' % (i, len(tb.rows), len(tb.columns)))
        for j, row in enumerate(tb.rows[:3]):
            cells = [ (c.text or '').strip().replace('\n',' ')[:38] for c in row.cells ]
            print('      r%d %s' % (j, cells))
