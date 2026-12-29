# -*- coding: utf-8 -*-
u"""P0 探针：卷名带「答案」的卷，文件里答案段到底在不在"""
import os, sys, sqlite3
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import parser, textkit

c = sqlite3.connect(r'data/app.db', timeout=60)
c.row_factory = sqlite3.Row
for rid in (20133, 14613, 20160):
    r = c.execute('SELECT * FROM resources WHERE id=?', (rid,)).fetchone()
    print(u'\n===== rid=%s %s' % (rid, (r['name'] or '')[:50]))
    print(u'  path exists:', os.path.exists(r['path']))
    media = os.path.join(r'E:\jin\netclass\data\media', str(rid))
    os.makedirs(media, exist_ok=True)
    try:
        lines, images = textkit.extract_text_lines(r['path'], media, 'p%d' % rid, subsup=False, rich=False)
    except Exception as e:
        print(u'  提取失败:', e)
        continue
    print(u'  文本行 %d，图片 %d' % (len(lines), len(images)))
    idx = parser.detect_answer_start(lines)
    print(u'  detect_answer_start →', idx)
    if idx:
        for l in lines[idx:idx + 12]:
            print(u'    ' + l[:90])
    print(u'  末尾 6 行：')
    for l in lines[-6:]:
        print(u'    ' + l[:90])
