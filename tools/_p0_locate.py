# -*- coding: utf-8 -*-
u"""定位：detect_answer_start 为什么选在 2220，真正答案区在哪"""
import os, sys, sqlite3, re
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import textkit, parser

c = sqlite3.connect(r'data/app.db', timeout=60)
c.row_factory = sqlite3.Row
rid = int(sys.argv[1]) if len(sys.argv) > 1 else 14613
r = c.execute('SELECT * FROM resources WHERE id=?', (rid,)).fetchone()
media = os.path.join(ROOT, 'data', 'media', str(rid))
os.makedirs(media, exist_ok=True)
lines, _ = textkit.extract_text_lines(r['path'], media, 'p%d' % rid)
print(u'rid=%s 共 %d 行, detect→%s' % (rid, len(lines), parser.detect_answer_start(lines)))

print(u'\n--- detect 命中位置 ±12 ---')
idx = parser.detect_answer_start(lines) or 0
for i in range(max(0, idx - 12), min(len(lines), idx + 8)):
    print(u'  [%d]%s %s' % (i, u'>>>' if i == idx else u'   ', lines[i][:95]))

# 找「题号回到 1」的位置（答案区起点常见特征）
print(u'\n--- 编号为 1 的行 ---')
for i, l in enumerate(lines):
    m = parser.NUM_LINE.match(l)
    if m and int(m.group(1)) == 1 and i > len(lines) * 0.3:
        print(u'  [%d] %s' % (i, l[:95]))

print(u'\n--- 3300~3450 行抽样（每 10 行一条）---')
for i in range(3300, min(3450, len(lines)), 10):
    print(u'  [%d] %s' % (i, lines[i][:95]))
