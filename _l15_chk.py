# -*- coding: utf-8 -*-
import random
import sqlite3

c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = c.execute("select id,old,new from _d445_bak where field='stem'").fetchall()
print('已写库 stem 数', len(rows))
random.seed(3)
for q, o, n in random.sample(rows, 22):
    print('-' * 68)
    print(q, '| OLD ...', o[-72:].replace('\n', ' ⏎ '))
    print('   NEW ...', n[-72:].replace('\n', ' ⏎ '))
