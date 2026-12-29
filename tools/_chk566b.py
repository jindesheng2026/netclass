# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for kw in ('深圳初中生','捷思课堂','深学汇'):
    n, = c.execute("select count(*) from questions where stem like ? or answer like ? or analysis like ?",
                   ('%%%s%%' % kw,)*3).fetchone()
    print("%-8s 剩 %d" % (kw, n))
s, = c.execute("select coalesce(analysis,'')||coalesce(stem,'') from questions where id=683566").fetchone()
print("683566:", repr(s[:150]))
c.close()
