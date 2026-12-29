# -*- coding: utf-8 -*-
import sqlite3, re
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
PATS = {
 '关注公众号获取资料': r'关注[微]?信?公众号[^。！!\n]{0,20}获取更多[^。！!\n]{0,10}[！!。]?',
 '获取更多学习资料': r'获取更多(?:学习|优质)?资料',
 '扫码关注': r'扫码关注',
 '添加微信': r'添加(?:微信|老师)',
 '加微信好友': r'加微信(?:好友|号)',
 'QQ群号': r'QQ\s*群[:：号码]{0,3}\d{5,}',
 '更多资料请': r'更多(?:学习)?资料[，,]?请',
}
for name, p in PATS.items():
    n, = c.execute("select count(*) from questions where pickable=1 and (stem glob ? or answer glob ? or analysis glob ?)", ('*'+p+'*',)*3).fetchone() if False else (0,)
    # 用 python 侧匹配
    rows = c.execute("select id, resource_id, substr(coalesce(stem,''),1,4000), substr(coalesce(answer,''),1,4000), substr(coalesce(analysis,''),1,4000) from questions where pickable=1").fetchall()
    hit = []
    rx = re.compile(p)
    for qid, rid, s, a, an in rows:
        for f, t in (('stem', s), ('answer', a), ('analysis', an)):
            if t and rx.search(t):
                hit.append((qid, rid, f))
                break
    print("%-16s %d 题" % (name, len(hit)))
    if len(hit) <= 6:
        for h in hit:
            print("    ", h)
c.close()
