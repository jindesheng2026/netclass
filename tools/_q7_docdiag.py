# -*- coding: utf-8 -*-
"""诊断：名字含"答案"却判 0 答案的 .doc 卷"""
import os, sys, re, sqlite3
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
import parser, textkit, paper_class
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db')); c.row_factory = sqlite3.Row
r = dict(c.execute("select * from resources where name like '%3.4-实际问题与一元一次方程-课后训练(含答案).doc' limit 1").fetchone())
print('rid=%s path=%s' % (r['id'], r['path']))
lines, imgs = textkit.extract_text_lines(r['path'], os.path.join(ROOT, 'static', 'media', str(r['id'])), 'z%d' % r['id'])
print('行数 %d 图 %d' % (len(lines), len(imgs)))
hits = [(i, x.strip()[:56]) for i, x in enumerate(lines) if re.search(r'答案|解析|详解', x)]
print('含答案字样行 %d 条:' % len(hits))
for i, x in hits[:8]:
    print('  L%d %s' % (i, x))
print('末 14 行:')
for i, x in enumerate(lines[-14:], len(lines) - 14):
    print('  L%d %s' % (i, x.strip()[:60]))
a0 = parser.detect_answer_start(lines)
print('detect_answer_start =', a0, '| cls =', paper_class.classify('\n'.join(lines))['cls'])
qs = parser.parse_lines(list(lines), subject=r['subject'], route=paper_class.classify('\n'.join(lines)))
print('题 %d 有答案 %d' % (len(qs), sum(1 for q in qs if q.get('has_answer'))))
