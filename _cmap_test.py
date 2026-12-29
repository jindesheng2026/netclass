# -*- coding: utf-8 -*-
u"""测 cmap 补字是否生效：看数学式里的变量有没有回来"""
import sys, re
sys.stdout.reconfigure(encoding='utf-8')
import textkit

for rid in [int(x) for x in sys.argv[1:] if x.isdigit()] or [739760]:
    import sqlite3
    c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
    r = c.execute('SELECT path,name FROM resources WHERE id=?', (rid,)).fetchone()
    lines, _ = textkit.extract_text_lines(r['path'], media_dir=None, prefix='r')
    txt = u'\n'.join(lines)
    print('=' * 70)
    print(u'卷 %s %s' % (rid, (r['name'] or '')[:40]))
    print(u'行%d 字%d FFFD%d' % (len(lines), len(txt), txt.count(u'\ufffd')))
    for ln in lines:
        if re.search(u'方程组|计算|化简', ln) and re.search(u'[=＝]', ln):
            print(u'   %r' % ln[:96])
    print(u'   —— 含 x 的行数:', sum(1 for ln in lines if re.search(u'(?<![a-zA-Z])x(?![a-zA-Z])', ln)))
