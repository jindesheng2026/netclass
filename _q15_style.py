# -*- coding: utf-8 -*-
"""查库里不等式组 / 根号 / 上标的写法惯例"""
import sys
sys.path.insert(0, r'E:\jin\netclass')
import app, db

with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        print('== 不等式组写法 ==')
        for r in c.execute("select id,substr(stem,1,110) from questions where pickable=1 and stem like '%不等式组{%' limit 6").fetchall():
            print(' #%d %s' % (r[0], (r[1] or '').replace('\n', ' ⏎ ')))
        print('\n== 根号写法（√） ==')
        for r in c.execute("select id,substr(stem,1,110) from questions where pickable=1 and stem like '%√3%' limit 4").fetchall():
            print(' #%d %s' % (r[0], (r[1] or '').replace('\n', ' ⏎ ')))
        print('\n== 上标 ^( ) 写法 ==')
        for r in c.execute("select id,substr(stem,1,110) from questions where pickable=1 and stem like '%^(%' limit 4").fetchall():
            print(' #%d %s' % (r[0], (r[1] or '').replace('\n', ' ⏎ ')))
        print('\n== 渲染验证 ==')
        for t in [u'不等式组{x≤1，x+3>1}的所有整数解的和是 ____．',
                  u'已知 3×9^(m)×27^(m)=3^(21)，求 8^(m-1)÷2^(2m) 的值．',
                  u'在数轴上表示 √3 的点与表示数-3的点之间的距离是 ____．']:
            print(' IN :', t)
            print(' OUT:', str(app.render_q(t, 741820, opt=False))[:260])
            print()
