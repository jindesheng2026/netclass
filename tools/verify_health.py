# -*- coding: utf-8 -*-
"""verify_health.py —— 验证体检修复效果 + 组卷未受影响"""
import sqlite3, sys, os, re
sys.path.insert(0, r'E:\jin\netclass')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
c.row_factory = sqlite3.Row

print('池内题数:', c.execute('select count(*) from questions where pickable=1').fetchone()[0])
print('闸内卷数:', c.execute("select count(*) from pool_block where coalesce(active,1)=1").fetchone()[0])
print('qc:stemlost 卷:', c.execute("select count(*) from pool_block where reason='qc:stemlost' and coalesce(active,1)=1").fetchone()[0])

print('\n--- 抽验 A2 改动（答案已规整）---')
for r in c.execute("""select id,answer,substr(stem,1,30) s from questions
                      where pickable=1 and answer glob '[A-H]' and substr(stem,1,1)<>'' limit 3"""):
    print('  #%d ans=%r %s' % (r['id'], r['answer'], (r['s'] or '')[:30]))

print('\n--- 抽验 A1 分值（原 102 卷全 0 分）---')
for r in c.execute("""select resource_id, count(*) n, group_concat(distinct score) sc
                      from questions where resource_id in (35005,34687,39686) and pickable=1
                      group by resource_id"""):
    print('  卷%d %d题 分值=%s' % (r['resource_id'], r['n'], r['sc']))

print('\n--- 抽验 B1 已出池 ---')
r = c.execute("select count(*) from questions where pickable=0 and stem like 'A.%'").fetchone()[0]
print('  pickable=0 且题干以 A. 开头:', r)

print('\n--- 组卷回归 ---')
os.chdir(r'E:\jin\netclass')
import app as A
with A.app.test_request_context('/'):
    for g, s in (('九年级', '数学'), ('八年级', '物理'), ('七年级', '语文')):
        try:
            qs = A.pick_questions(1, g, s, '', 20)
            print('  %s%s -> %d 题' % (g, s, len(qs)))
        except Exception as e:
            print('  %s%s 失败: %s' % (g, s, e))
c.close()
