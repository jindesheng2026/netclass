# -*- coding: utf-8 -*-
r"""gate_verify.py —— 组卷闸落地后的验证"""
import sqlite3, sys
sys.path.insert(0, r'E:\jin\netclass')
import pick_rules

c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
q = c.execute
w = ' and '.join(pick_rules.QUERY_WHERE)
base = ' from questions q join resources r on r.id=q.resource_id where ' + w

print('pickable=1 总题数     :', q('select count(*) from questions where pickable=1').fetchone()[0])
print('组卷池(不限学段)      :', q('select count(*)' + base).fetchone()[0])
print('组卷池(小学+初中)     :', q("select count(*)" + base +
      " and coalesce(trim(r.stage),'') in ('小学','初中')").fetchone()[0])
print('卷级闸实际挡掉的题    :', q("""select count(*) from questions q join resources r on r.id=q.resource_id
      where q.pickable=1 and r.id in (select rid from pool_block where active=1)""").fetchone()[0])
print()
for rid, label in ((731120, '731120 B级(矢量化月考)'), (737721, '737721 B级(等腰三角形)'),
                   (732244, '732244 A级'), (738486, '738486 C级(已整卷重建)'),
                   (27290, '27290 未分级(手工修过)'), (738324, '738324 C级')):
    n = q('select count(*)' + base + ' and r.id=?', (rid,)).fetchone()[0]
    print('%-24s 可组卷题数: %d' % (label, n))
print()
print('抽样 5 题（新池）:')
for r in q('select q.id, substr(q.stem,1,70)' + base + ' order by random() limit 5'):
    print('  #%s %s' % (r[0], (r[1] or '').replace('\n', ' ')))
print()
print('抽 5 题验证已无 FFFD / - + -:')
print('  FFFD       :', q("select count(*) from questions where pickable=1 and instr(stem,char(65533))>0").fetchone()[0])
print("  '- + -'    :", q("select count(*) from questions where pickable=1 and instr(stem,'- + -')>0").fetchone()[0])
c.close()
