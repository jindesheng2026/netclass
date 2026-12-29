# -*- coding: utf-8 -*-
import sys, os, re
sys.path.insert(0, r'E:\jin\netclass')
import db

HINT = re.compile(u'下表|统计表|如下表|表中|表格')
TOK = re.compile(r'[^\s]+')
NUMISH = re.compile(r'^[-+﹣－]?\d+(\.\d+)?%?$|^[A-Za-z]{1,2}$|^[（(]?[A-Za-z0-9]{1,3}[)）]$')

ID = int(sys.argv[1])
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    r = c.execute('select id,stem from questions where id=?', (ID,)).fetchone()
stem = r[1]
print('ID', r[0], 'len', len(stem))
print('含 | ?', '|' in stem, ' 含表提示 ?', bool(HINT.search(stem)))
lines = [l.strip() for l in stem.split('\n') if l.strip()]
print('行数', len(lines))
for k, l in enumerate(lines):
    print('  [%d] %r -> toks=%d' % (k, l, len(TOK.findall(l))))
