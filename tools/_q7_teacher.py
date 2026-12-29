# -*- coding: utf-8 -*-
"""教师版答案抽取回归：739068 为何 0 答案"""
import os, sys, sqlite3
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
import parser, textkit, paper_class
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db')); c.row_factory = sqlite3.Row
for rid in (739068, 739545, 743396):
    r = dict(c.execute('select id,path,name,subject from resources where id=?', (rid,)).fetchone())
    media = os.path.join(ROOT, 'static', 'media', str(rid))
    lines, imgs = textkit.extract_text_lines(r['path'], media, 'd%d' % rid)
    cls = paper_class.classify('\n'.join(lines))
    a0 = parser.detect_answer_start(lines)
    qs = parser.parse_lines(list(lines), subject=r['subject'], route=cls)
    na = sum(1 for q in qs if q.get('has_answer'))
    print('\n=== %s | 行%d | 答案区=%s | cls=%s/%s | 题%d 有答案%d' %
          (r['name'][:50], len(lines), a0, cls['cls'], cls['sub'], len(qs), na))
    for q in qs[:3]:
        print('   #%s type=%s opt=%d has=%s\n     stem=%s\n     answer=%r' %
              (q['seq'], q['qtype'], len(q['options']), q.get('has_answer'),
               (q.get('stem') or '')[:70].replace('\n', ' '), (q.get('answer') or '')[:50]))
    # 无路由对照
    qs2 = parser.parse_lines(list(lines), subject=r['subject'], route=None)
    print('   关路由: 题%d 有答案%d' % (len(qs2), sum(1 for q in qs2 if q.get('has_answer'))))
