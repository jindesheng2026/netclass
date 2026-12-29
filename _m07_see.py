# -*- coding: utf-8 -*-
import sqlite3

c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for q in (1043313, 2126712, 2184340, 1096234, 1679229):
    s, a, rid = c.execute("select stem,analysis,resource_id from questions where id=?", (q,)).fetchone()
    print('=' * 74)
    print(q, 'rid', rid)
    print('STEM:', (s or '').replace('\n', ' ⏎ '))
    print('ANAL:', (a or '').replace('\n', ' ⏎ ')[:700])
