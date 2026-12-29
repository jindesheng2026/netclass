# -*- coding: utf-8 -*-
"""dump 单卷全部文本行，查答案痕迹是否真的不在文本里"""
import os
import re
import sqlite3
import sys
import tempfile

ROOT = r'E:\jin\netclass'
os.chdir(ROOT)
sys.path.insert(0, ROOT)
import textkit  # noqa

RID = int(sys.argv[1])
c = sqlite3.connect('data/app.db')
c.row_factory = sqlite3.Row
r = c.execute('SELECT * FROM resources WHERE id=?', (RID,)).fetchone()
tmp = tempfile.mkdtemp(prefix='dump_')
lines, imgs = textkit.extract_text_lines(r['path'], tmp, 'x')
out = os.path.join(ROOT, 'data', 'export', '_dump_%d.txt' % RID)
with open(out, 'w', encoding='utf-8') as f:
    for i, ln in enumerate(lines):
        f.write('%04d| %s\n' % (i, ln))
print('行 %d 写到 %s' % (len(lines), out))
print('含"答案"的行：', sum(1 for x in lines if '答案' in x))
print('目录里同名前缀的文件：')
d = os.path.dirname(r['path'])
base = os.path.splitext(os.path.basename(r['path']))[0][:12]
for fn in os.listdir(d):
    if fn.startswith(base[:8]):
        print('   ', fn)
try:
    textkit.close_word()
except Exception:
    pass
