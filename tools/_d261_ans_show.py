# -*- coding: utf-8 -*-
"""看某卷答案段原文"""
import sys, sqlite3, re
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import textkit

for RID in [int(x) for x in sys.argv[1:]]:
    con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
    con.row_factory = sqlite3.Row
    r = con.execute('SELECT id,name,path FROM resources WHERE id=?', (RID,)).fetchone()
    print('\n======== %s %s ========' % (RID, r['name'][:46]))
    lines, _ = textkit.extract_text_lines(r['path'], r'E:\jin\netclass\data\media\_probe261', 'p%d' % RID)
    st = 0
    for i, t in enumerate(lines):
        if re.search(r'参考答案|答案与解析|答案\s*[:：]\s*$', (t or '')):
            st = i
    print('答案段起始 %d / 共 %d 行' % (st, len(lines)))
    for i in range(st, min(st + 18, len(lines))):
        print('  %3d %r' % (i, (lines[i] or '')[:76]))
