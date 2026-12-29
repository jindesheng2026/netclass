# -*- coding: utf-8 -*-
import sqlite3, re
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
n, = c.execute("select count(*) from questions where stem like '%深学汇%' or answer like '%深学汇%' or analysis like '%深学汇%'").fetchone()
print("剩余深学汇", n)
# 其他机构水印形态
rows = c.execute("select id, resource_id, stem, answer, analysis from questions where pickable=1 and (stem like '%公众号%' or answer like '%公众号%' or analysis like '%公众号%')").fetchall()
print("剩余含公众号", len(rows))
for qid, rid, s, a, an in rows[:12]:
    t = (s or '') + (a or '') + (an or '')
    i = t.find('公众号')
    print("\n#%s 卷%s" % (qid, rid), repr(t[max(0,i-60):i+80]))
c.close()
