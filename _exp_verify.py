# -*- coding: utf-8 -*-
u"""接入后单卷验证"""
import sys, re, sqlite3
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'E:\jin\netclass')
import importlib, textkit
importlib.reload(textkit)
c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
for rid in (734502, 734981, 735055):
    p = c.execute('SELECT path,subject FROM resources WHERE id=?', (rid,)).fetchone()
    if not p or not p['path'].lower().endswith('.pdf'):
        print(rid, u'非pdf/不存在'); continue
    r = textkit.extract_pdf(p['path'])
    txt = r[0] if isinstance(r, tuple) else r
    lines = txt if isinstance(txt, list) else str(txt).split('\n')
    lines = [x if isinstance(x, str) else str(x) for x in lines]
    s = '\n'.join(lines)
    print(u'=' * 66)
    n_x2 = len(re.findall(u'[𝑥x]2', s))
    print(u'卷%d %s  FFFD=%d  上标2=%d  上标3=%d  下标0=%d  x2残留=%d'
          % (rid, p['subject'], s.count(u'\ufffd'), s.count(u'²'), s.count(u'³'),
             s.count(u'₀'), n_x2))
    for ln in lines:
        if u'2024' in ln or u'²' in ln:
            print(u'  |', ln[:120])
