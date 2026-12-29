# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for code in ("\uf056", "\uf03d", "\uf02d", "\ue003", "\uf04c"):
    r = c.execute("select id, substr(stem,1,160) from questions where pickable=1 and stem like ? limit 1", ("%" + code + "%",)).fetchone()
    if not r:
        print(code, "无样本"); continue
    s = r[1]
    i = s.find(code)
    print("%s (U+%04X) qid=%s ... %s" % (code, ord(code), r[0], repr(s[max(0,i-30):i+30])))
