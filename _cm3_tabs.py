# -*- coding: utf-8 -*-
import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'data\app.db', timeout=60)
for x in c.execute("SELECT name FROM sqlite_master WHERE type='table' AND (name LIKE '%cm%' OR name LIKE '%bak%') ORDER BY name"):
    print(x[0], c.execute('SELECT count(*) FROM "%s"' % x[0]).fetchone()[0])
