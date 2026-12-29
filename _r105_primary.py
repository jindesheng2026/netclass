# -*- coding: utf-8 -*-
import sqlite3, re, collections
con=sqlite3.connect(r'E:\jin\netclass\data\app.db')
c=collections.Counter()
for (p,) in con.execute("SELECT path FROM resources WHERE stage='小学' AND subject='数学' LIMIT 4000"):
    m=re.search(r'一年级|二年级|三年级|四年级|五年级|六年级|一上|一下|二上|二下|三上|三下|四上|四下|五上|五下|六上|六下|1年级|2年级|3年级|4年级|5年级|6年级|小学',p or '')
    c[m.group(0) if m else '未标']+=1
print(c.most_common(20))
for (p,) in con.execute("SELECT path FROM resources WHERE stage='小学' AND subject='数学' LIMIT 8"):
    print(p)
