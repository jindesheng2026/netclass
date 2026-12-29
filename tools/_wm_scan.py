# -*- coding: utf-8 -*-
import sqlite3, re, collections
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
KW = ['公众号','微信','扫码','二维码','加群','关注我们','深学汇','侵权','需要更多','免费下载']
cond = ' or '.join(['stem like ?']*len(KW))
rows = c.execute("select id, resource_id, stem from questions where pickable=1 and (%s)" % cond,
                 ['%%%s%%' % k for k in KW]).fetchall()
print("命中 %d 题" % len(rows))
# 判断是否在末尾 250 字内
tail_hit = 0
pat = collections.Counter()
samples = []
for qid, rid, s in rows:
    tail = s[-250:]
    hit = [k for k in KW if k in tail]
    if hit:
        tail_hit += 1
        if len(samples) < 25:
            samples.append((qid, rid, hit, tail.replace('\n', ' ')))
print("水印关键在末尾 250 字内 %d 题" % tail_hit)
for qid, rid, hit, tail in samples:
    print("\n#%s 卷%s %s" % (qid, rid, ','.join(hit)))
    print("   尾部:", tail[:210])
c.close()
