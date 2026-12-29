# -*- coding: utf-8 -*-
"""摸清历史出池备份表：字段、条数、能用来回购什么"""
import sqlite3, sys, json
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
tabs = [r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '_%bak%'")]
print('备份表', len(tabs))
for t in tabs:
    try:
        n = c.execute('SELECT COUNT(*) FROM "%s"' % t).fetchone()[0]
        cols = [r[1] for r in c.execute('PRAGMA table_info("%s")' % t)]
        print('  %-26s %8d  %s' % (t, n, ','.join(cols)))
    except Exception as e:
        print('  ', t, e)
print()
for t in ('_pick_bak', '_r01_bak_20261211'):
    try:
        r = c.execute('SELECT * FROM "%s" LIMIT 1' % t).fetchone()
        print('===', t, '样本')
        print(json.dumps(dict(r), ensure_ascii=False)[:800])
    except Exception as e:
        print(t, '取样本失败', e)
