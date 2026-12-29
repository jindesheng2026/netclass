# -*- coding: utf-8 -*-
import sqlite3
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
for pat in ('%分层练习%', '%一课一练%', '%同步练习%', '%课时练%', '%解析版%', '%学生版%'):
    print(pat, con.execute('SELECT COUNT(*) FROM resources WHERE name LIKE ?', (pat,)).fetchone()[0])
print('三类合计', con.execute(
    "SELECT COUNT(*) FROM resources WHERE name LIKE '%分层练习%' OR name LIKE '%一课一练%' OR name LIKE '%同步练习%'").fetchone()[0])
