# -*- coding: utf-8 -*-
import sqlite3
import os
import sys

sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app
print([r for r in app.app.url_map.iter_rules() if 'login' in str(r)][:5])
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory = sqlite3.Row
print([dict(r) for r in c.execute('select id,username,name,role from users limit 8')])
