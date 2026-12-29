# -*- coding: utf-8 -*-
"""验证一行多答案拆分行：740844 应从 0 答变有答案"""
import os, sys, sqlite3
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
import parser, textkit, paper_class
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db')); c.row_factory = sqlite3.Row
for rid in (740844, 739851):
    r = dict(c.execute('select * from resources where id=?', (rid,)).fetchone())
    lines, imgs = textkit.extract_text_lines(r['path'], os.path.join(ROOT, 'static', 'media', str(rid)), 'k%d' % rid)
    cls = paper_class.classify('\n'.join(lines))
    qs = parser.parse_lines(list(lines), subject=r['subject'], route=cls)
    na = sum(1 for q in qs if q.get('has_answer'))
    print('=== %s %s\n  cls=%s 题%d 有答案%d' % (rid, r['name'][:46], cls['cls'], len(qs), na))
    for q in qs[:4]:
        print('   #%s A=%r' % (q['seq'], (q.get('answer') or '')[:44]))
