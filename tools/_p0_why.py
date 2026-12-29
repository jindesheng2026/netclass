# -*- coding: utf-8 -*-
u"""查 2220 行为什么被判成答案区起点"""
import os, sys, sqlite3, re
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import textkit, parser

c = sqlite3.connect(r'data/app.db', timeout=60)
c.row_factory = sqlite3.Row
r = c.execute('SELECT * FROM resources WHERE id=14613').fetchone()
media = os.path.join(ROOT, 'data', 'media', '14613')
lines, _ = textkit.extract_text_lines(r['path'], media, 'p14613')
for i in range(2214, 2226):
    print(u'[%d] %r' % (i, lines[i]))

print(u'\n--- 各常量对 2214-2224 的匹配 ---')
for i in range(2214, 2225):
    ln = lines[i]
    print(u'[%d] ANS_HEAD=%s ANS_MARK=%s NUM_LINE=%s' % (
        i, bool(parser.ANS_HEAD.match(ln)),
        bool(parser.ANS_MARK.search(ln)),
        bool(parser.NUM_LINE.match(ln))))

print(u'\nANS_HEAD 模式：', parser.ANS_HEAD.pattern[:220])
