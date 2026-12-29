# -*- coding: utf-8 -*-
import re, sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for qid in (683566, 683567, 683561, 639435):
    s, = c.execute("select coalesce(analysis,'')||coalesce(stem,'') from questions where id=?", (qid,)).fetchone()
    i = s.find('深圳初中生')
    print("#%s" % qid, repr(s[max(0,i-60):i+40]) if i>=0 else '(无水印)')
c.close()
