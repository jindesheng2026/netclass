# -*- coding: utf-8 -*-
import sqlite3, sys, json
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
G = "stem glob 'A.*' or stem glob 'A．*' or stem glob 'A、*' or stem glob 'A, *'"
print('9346 剩余以 A 开头的题:')
for r in c.execute("select id,seq,substr(stem,1,40) from questions where resource_id=9346 and (%s)" % G):
    print('  ', r[0], 'seq', r[1], '|', r[2])
print('9346 总题数:', c.execute('select count(*) from questions where resource_id=9346').fetchone()[0])
print('9346 无选项题:', c.execute("select count(*) from questions where resource_id=9346 and (options is null or options in ('','[]'))").fetchone()[0])
