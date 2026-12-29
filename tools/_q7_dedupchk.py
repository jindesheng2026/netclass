# -*- coding: utf-8 -*-
"""卷内合并修复回归：739068 应回到 37 题/33 答案，历史好卷 732806 等不应翻倍"""
import os, sys, sqlite3
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
import parser, textkit, paper_class
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db')); c.row_factory = sqlite3.Row
for rid in (739068, 739545, 743396, 739103, 732806, 732808, 732817):
    r = c.execute('select id,path,name,subject from resources where id=?', (rid,)).fetchone()
    if not r or not os.path.exists(r['path']):
        print('%s 不在库' % rid); continue
    r = dict(r)
    lines, imgs = textkit.extract_text_lines(r['path'], os.path.join(ROOT, 'static', 'media', str(rid)), 'r%d' % rid)
    cls = paper_class.classify('\n'.join(lines))
    raw = parser.parse_lines(list(lines), subject=r['subject'], route=cls)
    merged, nd = parser._merge_paper_dup(list(raw))
    print('%-6s 原题%3d 合并掉%2d 剩%3d 有答案%3d | %s' % (
        rid, len(raw), nd, len(merged), sum(1 for q in merged if q.get('has_answer')), r['name'][:44]))
