# -*- coding: utf-8 -*-
u"""debug：紧凑答案行为什么没匹配上"""
import os, sys, sqlite3, re
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import textkit

c = sqlite3.connect(r'data/app.db', timeout=60)
c.row_factory = sqlite3.Row
r = c.execute('SELECT * FROM resources WHERE id=14613').fetchone()
media = os.path.join(ROOT, 'data', 'media', '14613')
lines, _ = textkit.extract_text_lines(r['path'], media, 'p14613')
for i in (3288, 3289, 3290, 3291, 3307, 4148, 4176):
    print(u'[%d] %r' % (i, lines[i]))

KEY = re.compile(u'(?:^|\\s)(\\d{1,3})\\s*[.．、]\\s*([A-D])')
for i in (3290, 3307, 4148, 4176):
    ms = KEY.findall(lines[i])
    print(u'[%d] findall=%d %s' % (i, len(ms), ms[:10]))
