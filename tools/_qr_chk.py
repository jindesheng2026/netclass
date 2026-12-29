# -*- coding: utf-8 -*-
import sqlite3, re
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for kw in ('二维码','扫码关注','扫一扫','长按识别'):
    rows = c.execute("select id, resource_id, coalesce(stem,''), coalesce(answer,''), coalesce(analysis,'') from questions where pickable=1 and (stem like ? or answer like ? or analysis like ?) limit 20",
                     ('%%%s%%' % kw,)*3).fetchall()
    print("\n=== %s 剩 %d" % (kw, len(rows)))
    for qid, rid, s, a, an in rows[:8]:
        t = s + '|' + a + '|' + an
        i = t.find(kw)
        print("  #%s 卷%s" % (qid, rid), repr(t[max(0,i-45):i+45]))
c.close()
