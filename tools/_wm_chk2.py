# -*- coding: utf-8 -*-
import sqlite3, re
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for kw in ('深圳初中生','捷思课堂','深学汇','公众号','二维码','扫码关注'):
    n, = c.execute("select count(*) from questions where stem like ? or answer like ? or analysis like ?",
                   ('%%%s%%' % kw,)*3).fetchone()
    print("%-8s 剩 %d" % (kw, n))
print("\n--- 残留「公众号」样例")
for qid, rid, s, a, an in c.execute("select id, resource_id, coalesce(stem,''), coalesce(answer,''), coalesce(analysis,'') from questions where pickable=1 and (stem like '%公众号%' or answer like '%公众号%' or analysis like '%公众号%') limit 400"):
    t = s + '|' + a + '|' + an
    i = t.find('公众号')
    print("#%s 卷%s" % (qid, rid), repr(t[max(0,i-45):i+55]))
c.close()
