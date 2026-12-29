# -*- coding: utf-8 -*-
import sqlite3, re
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
qid = 1178482
s, = c.execute("select stem from questions where id=?", (qid,)).fetchone()
t = re.sub(r'20\d\d[-—]20\d\d学年[\s\S]{0,200}?微信[:：]?', '', s)
t = re.sub(r'[ \t]{2,}', ' ', t).strip()
c.execute("update questions set stem=? where id=?", (t, qid))
c.commit(); c.close()
print(repr(t[-160:]))
