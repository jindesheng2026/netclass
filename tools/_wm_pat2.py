# -*- coding: utf-8 -*-
import sqlite3, re, collections
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rx = re.compile(r'关注[微]?信?公众号[^。！!\n]{0,20}获取更多[^。！!\n]{0,10}[！!。]?')
rows = c.execute("select id, resource_id, coalesce(stem,''), coalesce(answer,''), coalesce(analysis,'') from questions where pickable=1 and (stem like '%公众号%' or answer like '%公众号%' or analysis like '%公众号%')").fetchall()
hit = []
for qid, rid, s, a, an in rows:
    for f, t in (('stem', s), ('answer', a), ('analysis', an)):
        m = rx.search(t)
        if m:
            hit.append((qid, rid, f, m.group(0), t[max(0,m.start()-50):m.end()+30]))
            break
print("命中 %d 题" % len(hit))
byv = collections.Counter(h[1] for h in hit)
print("按卷 TOP:", byv.most_common(10))
for h in hit[:18]:
    print("\n#%s 卷%s %s" % (h[0], h[1], h[2]))
    print("   匹配:", repr(h[3]))
    print("   上下文:", repr(h[4]))
c.close()
