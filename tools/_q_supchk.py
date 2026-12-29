# -*- coding: utf-8 -*-
"""测数学 PDF 开 subsup 是否恢复上标/分数（rid=742878 / rid=731490）"""
import os, sys
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT); os.chdir(ROOT)
import textkit, db
for rid, key in ((742878, '同类项'), (731490, '相反数')):
    r = db.q1('SELECT path, name FROM resources WHERE id=?', (rid,))
    if not r:
        print('rid=%d 不在库' % rid); continue
    print('=' * 60)
    print('rid=%d %s' % (rid, (r['name'] or '')[:50]))
    for tag, ss in (('subsup=off', False), ('subsup=on', True)):
        try:
            lines, imgs = textkit.extract_text_lines(r['path'], subsup=ss)
        except Exception as e:
            print('  %s 失败 %s' % (tag, e)); continue
        idx = [i for i, x in enumerate(lines) if key in x]
        print('  %s 行%d 命中%d' % (tag, len(lines), len(idx)))
        for i in (idx[:3] if idx else []):
            print('     %4d %s' % (i, lines[i][:90]))
            for j in range(i + 1, min(i + 3, len(lines))):
                print('     %4d %s' % (j, lines[j][:90]))
