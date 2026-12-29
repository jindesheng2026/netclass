# -*- coding: utf-8 -*-
import sqlite3, sys, json
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
print('备份:', c.execute('select count(*) from _rescue_bak_20261211').fetchone()[0])
for r in c.execute('select id,seq,stem,options from questions where id in (2086687,2086696,2086707,2089555)'):
    print(' ', r[0], 'seq', r[1], '|', (r[2] or '')[:44])
    print('     opt:', json.loads(r[3] or '[]'))
G = "stem glob 'A.*' or stem glob 'A．*' or stem glob 'A、*' or stem glob 'A, *'"
print('题干以 A 开头的在池题:', c.execute(
    "select count(*) from questions where pickable=1 and qtype in ('choice','multi') and (%s)" % G).fetchone()[0])
