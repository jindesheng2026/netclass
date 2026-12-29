# -*- coding: utf-8 -*-
"""抽查被 gate 判无答案的卷，原文里到底有没有答案区"""
import os, sys, re, sqlite3
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
import parser, textkit
DB = os.path.join(ROOT, 'data', 'app.db')
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
for rid in (739103, 739110, 739068):
    r = dict(c.execute('select id,path,name,ext from resources where id=?', (rid,)).fetchone())
    media = os.path.join(ROOT, 'static', 'media', str(rid))
    lines, imgs = textkit.extract_text_lines(r['path'], media, 'chk%d' % rid, subsup=False)
    print('\n=== rid=%s %s' % (rid, r['name'][:60]))
    txt = '\n'.join(lines)
    hits = [(i, x.strip()[:50]) for i, x in enumerate(lines) if re.search(r'答案|解析|详解|参考答案', x)]
    print('  行数 %d，含"答案/解析"字样的行 %d' % (len(lines), len(hits)))
    for i, x in hits[:6]:
        print('    L%d %s' % (i, x))
    if hits:
        for i, x in hits[-4:]:
            print('    ..L%d %s' % (i, x))
    print('  末 6 行:', [x.strip()[:40] for x in lines[-6:]])
