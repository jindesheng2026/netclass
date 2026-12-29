# -*- coding: utf-8 -*-
u"""查真相：提取结果里到底有没有答案段（grep 答案 + 表格行）"""
import os, sys, sqlite3, re
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import textkit

c = sqlite3.connect(r'data/app.db', timeout=60)
c.row_factory = sqlite3.Row
for rid in (20133, 14613, 20160):
    r = c.execute('SELECT * FROM resources WHERE id=?', (rid,)).fetchone()
    media = os.path.join(ROOT, 'data', 'media', str(rid))
    os.makedirs(media, exist_ok=True)
    print(u'\n===== rid=%s %s' % (rid, (r['name'] or '')[:46]))
    lines, _ = textkit.extract_text_lines(r['path'], media, 'p%d' % rid)
    print(u'  总行 %d' % len(lines))
    kw = [i for i, l in enumerate(lines) if re.search(u'答案|解析|详解|参考答案', l)]
    print(u'  含「答案/解析/详解」的行 %d 处，首次位置 %s / 共 %d 行' % (
        len(kw), kw[0] if kw else None, len(lines)))
    for i in kw[:10]:
        print(u'    [%d] %s' % (i, lines[i][:88]))
    tb = [i for i, l in enumerate(lines) if l.count('|') >= 3]
    print(u'  表格行（含 ≥3 个 |）%d 行，前 6：' % len(tb))
    for i in tb[:6]:
        print(u'    [%d] %s' % (i, lines[i][:88]))
    print(u'  末 12 行：')
    for i, l in enumerate(lines[-12:], start=len(lines) - 12):
        print(u'    [%d] %s' % (i, l[:88]))
