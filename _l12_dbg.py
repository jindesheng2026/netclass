# -*- coding: utf-8 -*-
import re
import sqlite3

c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for q in (1721028, 1773964, 1268517, 129120):
    a, s = c.execute("select answer,stem from questions where id=?", (q,)).fetchone()
    print('=' * 60)
    print(q, 'answer=', repr(a))
    print('stem=', repr(s))
    print('has 全角空格?', '\\u3000' in s)
