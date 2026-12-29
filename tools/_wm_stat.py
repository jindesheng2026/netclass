# -*- coding: utf-8 -*-
import sqlite3, re
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("=== #1178482 全文")
s, = c.execute("select stem from questions where id=1178482").fetchone()
print(s)
print("\n=== 全库水印关键词统计（stem/answer/analysis 任一命中，pickable=1）")
kw = ['公众号', '微信', '扫码', '二维码', 'QQ群', '加群', '关注我们', '深学汇', '学科网', '版权所有', '侵权', '需要更多', '免费下载']
for k in kw:
    n, = c.execute("select count(*) from questions where pickable=1 and (stem like ? or answer like ? or analysis like ?)",
                   ('%%%s%%' % k,)*3).fetchone()
    print("  %-8s %d" % (k, n))
c.close()
