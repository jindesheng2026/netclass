# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db, app
NEW=(u'甲、乙、丙、丁四名运动员参加射击项目选拔赛，每人射击 12 次，成绩的平均数 x̄（单位：环）和方差 s² 如下表：\n'
     u'| | 甲 | 乙 | 丙 | 丁 |\n'
     u'| 平均数/环 | 9.4 | 9.4 | 8.2 | 8.5 |\n'
     u'| 方差 s² | 0.17 | 0.46 | 0.16 | 2.85 |\n'
     u'根据表中数据，你认为应该推荐运动员________去参赛，更有把握赢得比赛．')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('insert into _q6_bak select * from questions where id=?',[1964052])
    c.execute('update questions set stem=? where id=?',[NEW,1964052])
    c.commit()
    print(tuple(c.execute('select stem from questions where id=?',[1964052]).fetchone())[0])
with app.app.test_request_context('/'):
    print('---render---')
    print(app.render_q(NEW, 738430, opt=False)[:1200])
