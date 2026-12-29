# -*- coding: utf-8 -*-
"""看 parse_resource 全链路后的题数（23→10 差在哪里）+ 答案册答案区格式"""
import os, sys, re, sqlite3
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
import parser, textkit, paper_class
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db')); c.row_factory = sqlite3.Row

# 1) 答案册答案区格式
r = dict(c.execute("select * from resources where id=740844").fetchone())
lines, imgs = textkit.extract_text_lines(r['path'], os.path.join(ROOT, 'static', 'media', '740844'), 'h740844')
print('=== 740844 答案区(579) 起 26 行 ===')
for i, x in enumerate(lines[579:605], 579):
    print('  L%d %s' % (i, x.strip()[:70]))

# 2) 739851 全链路
for rid in (739851,):
    r = dict(c.execute("select * from resources where id=?", (rid,)).fetchone())
    st, qs, msg, qu = parser.parse_resource(r)
    print('\n=== %s parse_resource -> %s 题%d 质量%s' % (rid, st, len(qs), qu))
    print('  msg:', (msg or '')[:110])
    lines, imgs = textkit.extract_text_lines(r['path'], os.path.join(ROOT, 'static', 'media', str(rid)), 'i%d' % rid)
    raw = parser.parse_lines(list(lines), subject=r['subject'], route=paper_class.classify('\n'.join(lines)))
    print('  parse_lines 单独: %d 题' % len(raw))
    print('  前 3 题 stem 长度:', [len(q.get('stem') or '') for q in qs[:3]])
    print('  被丢题样例:', [(q.get('seq'), (q.get('stem') or '')[:30]) for q in raw if len(q.get('stem') or '') < 4][:3])
