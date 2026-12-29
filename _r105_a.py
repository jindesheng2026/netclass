# -*- coding: utf-8 -*-
import sqlite3, re, collections
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,stem FROM questions WHERE stem LIKE '%Ä%' LIMIT 40").fetchall()
pat=collections.Counter()
for r in rows:
    s=r['stem']
    if re.search(r'[a-zA-Z0-9]Ä[a-zA-Z0-9]',s): pat['新运算中缀 aÄb']+=1
    elif '定义' in s or '规定' in s: pat['定义新运算']+=1
    else: pat['其他']+=1
print('Ä 语境(前40)',dict(pat))
for r in rows[:8]:
    i=r['stem'].find('Ä'); print(r['id'],'|',re.sub(r'\s+',' ',r['stem'][max(0,i-12):i+12]))
# 真 FFFD � 全库计数
n=con.execute("SELECT COUNT(*) FROM questions WHERE stem LIKE '%�%' OR analysis LIKE '%�%' OR answer LIKE '%�%'").fetchone()[0]
print('真 FFFD � 题数',n)
con.close()
