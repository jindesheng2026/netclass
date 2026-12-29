# -*- coding: utf-8 -*-
import sqlite3, re, collections
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
PATS = {
 '更多资料扫码关注': r'[ \t\n]*更多资料扫码关注[ \t]*',
 '第X页共X页': r'[ \t\n]*第\s*\d+\s*页\s*[（(]\s*共\s*\d+\s*页\s*[)）][ \t]*',
 '严禁抄袭': r'[ \t\n]*严禁抄袭[^\n。！]{0,25}[ \t]*',
}
for name, p in PATS.items():
    rx = re.compile(p)
    rows = c.execute("select id, resource_id, coalesce(stem,''), coalesce(answer,''), coalesce(analysis,'') from questions where pickable=1 and (stem glob ? or answer glob ? or analysis glob ?)",
                     ('*' + name[:2] + '*',)*3).fetchall() if False else []
    # 全表 python 侧扫描（限制字段长度避免过大）
    tot = 0
    sample = []
    for qid, rid, s, a, an in c.execute("select id, resource_id, coalesce(stem,''), coalesce(answer,''), coalesce(analysis,'') from questions where pickable=1"):
        hit = False
        for t in (s, a, an):
            if t and rx.search(t):
                hit = True
                break
        if hit:
            tot += 1
            if len(sample) < 3:
                for t in (s, a, an):
                    m = rx.search(t) if t else None
                    if m:
                        sample.append((qid, rid, m.group(0)))
                        break
    print("%-14s %d 题  样例 %s" % (name, tot, sample))
c.close()
