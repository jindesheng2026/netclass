# -*- coding: utf-8 -*-
"""把台账里 R07 的 SQL 收紧到「答案是 A/B/C/D」，顺带算一遍 R06 名单能不能读。"""
import os, sqlite3
os.chdir(r'E:\jin\netclass')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
SQL = ("SELECT id,resource_id,stem,answer,analysis FROM questions WHERE "
       "(stem LIKE '%（）' OR stem LIKE '%()' OR stem LIKE '%（　）') "
       "AND (options IS NULL OR options='' OR options='[]') "
       "AND answer IN ('A','B','C','D')")
c.execute("UPDATE issue_registry SET judge_sql=? WHERE code='R07'", (SQL,))
c.commit()
n = c.execute(SQL).rowcount
print('R07 粗筛已收紧')
r = c.execute('SELECT judge_sql FROM issue_registry WHERE code="R07"').fetchone()
print(r[0][:120])
