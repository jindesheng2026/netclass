# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    def cnt(pat, col='stem'):
        return c.execute("select count(*) from questions where pickable=1 and %s like ?"%(col),[pat]).fetchone()[0]
    print('^(⋅) 题干', cnt('%^(⋅)%'))
    print('^(⋅) 答案', cnt('%^(⋅)%','answer'))
    print('^(⋅) 解析', cnt('%^(⋅)%','analysis'))
    print('^ 任意 题干', cnt('%^%'))
    print('sin2NN°', cnt('%sin2%'))
    print('凡 ^(...) 花式', cnt('%^(%'))
    # 抽 20 条 ^(...) 样本
    rows=c.execute("select id,substr(stem,1,200) from questions where pickable=1 and stem like '%^(%' limit 15").fetchall()
    for r in rows: print('  ',r[0],(r[1] or '').replace('\n','\\n')[:170])
