# -*- coding: utf-8 -*-
import sys, os, sqlite3
sys.path.insert(0, r'E:\jin\netclass')
os.chdir(r'E:\jin\netclass')
import app
with app.app.test_request_context('/'):
    for g, s_ in (('九年级', '数学'), ('八年级', '物理')):
        try:
            qs = app.pick_questions(1, g, s_, '', 20)
            print('组卷 %s%s：返回 %d 题' % (g, s_, len(qs)))
        except Exception as e:
            print('组卷 %s%s 异常: %s' % (g, s_, e))
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
print('池内可出卷题:', c.execute('select count(*) from questions where pickable=1').fetchone()[0])
print('Q 档卷:', c.execute("select count(*) from pool_block where reason like 'qc:%' and coalesce(active,1)=1").fetchone()[0])
c.close()
