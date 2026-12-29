# -*- coding: utf-8 -*-
import sqlite3, os
DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
print('subjects:', [dict(r) for r in c.execute("select subject,count(*) n from resources group by subject")])
print()
print('path 含七年级 的 subject 分布:')
for r in c.execute("select subject,count(*) n from resources where path like '%七年级%' group by subject"):
    print('  ', dict(r))
print()
print('subject=数学 且 path 含七年级:', c.execute("select count(*) from resources where subject='数学' and path like '%七年级%'").fetchone()[0])
print('subject=数学 总数:', c.execute("select count(*) from resources where subject='数学'").fetchone()[0])
print()
print('样本 12 条 (subject=数学, path 含七年级):')
for r in c.execute("select id,name,path,edition,book_term,unit,quality,question_count from resources where subject='数学' and path like '%七年级%' limit 12"):
    print('  ', dict(r))
print()
print('path 含 D:\\资料库 或 资料库 的:', c.execute("select count(*) from resources where path like '%资料库%'").fetchone()[0])
print('已知 path 样例:')
for r in c.execute("select path from resources limit 5"):
    print('  ', r[0])
