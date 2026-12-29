# -*- coding: utf-8 -*-
"""给计算训练「通用专项」补年级（名称无年级词，按知识点定；口径=北师大版册次）
用法: python tools\fill_calc_grade.py [--run]
"""
import sqlite3, sys, re
DB = r'E:\jin\netclass\data\app.db'
RUN = '--run' in sys.argv

# 计算训练专项：通用卷，不分版本；年级按北师大版册次（用户主市场）
TOPIC_GRADE = [
    ('有理数', '七年级'),
    ('整式的加减', '七年级'),
    ('一元一次方程', '七年级'),
    ('整式的乘除', '七年级'),      # 北师大七下；人教八上（差一学年，见规则 36）
    ('二元一次方程组', '八年级'),   # 北师大八上；人教七下
    ('一元一次不等式', '八年级'),   # 北师大八下；人教七下
    ('分式', '八年级'),
    ('二次根式', '八年级'),
    ('勾股定理', '八年级'),
    ('一元二次方程', '九年级'),
]

c = sqlite3.connect(DB, timeout=120)
c.text_factory = str
cur = c.cursor()
rows = cur.execute("""select id, name, stage, grade from resources
    where is_calc=1 and stage='初中' and coalesce(grade,'')=''""").fetchall()
print('初中计算训练无年级', len(rows))
plan = []
for rid, name, stage, grade in rows:
    hit = None
    for k, g in TOPIC_GRADE:
        if k in name:
            hit = g
            break
    plan.append((rid, name, hit))
    print(rid, '→', hit or '（未匹配，保持空）', '|', name[:44])
if RUN:
    n = 0
    for rid, name, g in plan:
        if g:
            cur.execute('update resources set grade=? where id=?', (g, rid))
            n += 1
    c.commit()
    print('已补年级', n, '卷')
    left = cur.execute("select count(*) from resources where is_calc=1 and stage='初中' and coalesce(grade,'')=''").fetchone()[0]
    print('剩余无年级', left)
else:
    print('（干跑，未写库）')
