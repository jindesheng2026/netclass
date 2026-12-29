# -*- coding: utf-8 -*-
"""看一眼某份资料的抽取文本：python tools/peek_text.py <rid> [行数]"""
import os, re, sys, sqlite3
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
rid = int(sys.argv[1]); n = int(sys.argv[2]) if len(sys.argv) > 2 else 80
conn = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db')); conn.row_factory = sqlite3.Row
r = conn.execute('SELECT id,name,path FROM resources WHERE id=?', (rid,)).fetchone()
print('=' * 20, r['id'], r['name'])
print('path:', r['path'])
tmp = os.path.join(ROOT, 'data', '_peek', str(rid)); os.makedirs(tmp, exist_ok=True)
import textkit
lines, imgs = textkit.extract_text_lines(r['path'], tmp, 'pk')
print('行数 %d  图 %d  总字数 %d' % (len(lines), len(imgs), sum(len(x) for x in lines)))
NUM = re.compile(r'^\s*(\d{1,3})\s*[．、.]\s*(?!\d)')
hits = [ln[:40] for ln in lines if NUM.match(ln)]
print('题号行 %d 条: %s' % (len(hits), hits[:40]))
print('-' * 40, '正文前 %d 行' % n)
for i, ln in enumerate(lines[:n]):
    print('%3d| %s' % (i, ln[:100]))
