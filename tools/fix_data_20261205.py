# -*- coding: utf-8 -*-
"""2026-12-05 数据面修复（第一批，无风险项）
1) resources.question_count 按实际题目行数回填（79 卷不符）
2) stage 与 grade 真冲突修正：grade 有值且与 stage 矛盾时按 grade 定 stage；
   grade 空不算矛盾（1,759 卷 stage=高中/grade 空），只登记不改。
用法: python tools\fix_data_20261205.py [--run]
"""
import sqlite3, sys
DB = r'E:\jin\netclass\data\app.db'
RUN = '--run' in sys.argv
c = sqlite3.connect(DB, timeout=120)
c.execute('PRAGMA busy_timeout=120000')
c.text_factory = str
cur = c.cursor()

print('== stage × grade 交叉表 ==')
for r in cur.execute("""select coalesce(stage,'(空)'), coalesce(nullif(grade,''),'(空)'), count(*)
    from resources group by 1,2 order by 1,2"""):
    print(r)

print('\n== 真冲突（grade 有值且学段不符）==')
bad = cur.execute("""select id, name, stage, grade from resources where coalesce(grade,'')<>'' and
   not ((stage='小学' and grade in ('一年级','二年级','三年级','四年级','五年级','六年级'))
     or (stage='初中' and grade in ('七年级','八年级','九年级'))
     or (stage='高中' and grade in ('高一','高二','高三')))""").fetchall()
print('数量', len(bad))
for x in bad[:10]:
    print(x)

print('\n== question_count 不符 ==')
mis = cur.execute("""select r.id, coalesce(r.question_count,-1), (select count(*) from questions q where q.resource_id=r.id)
    from resources r where coalesce(r.question_count,-1) <> (select count(*) from questions q where q.resource_id=r.id)""").fetchall()
print('数量', len(mis), mis[:5])

if RUN:
    n = cur.execute("""update resources set question_count=(select count(*) from questions q where q.resource_id=resources.id)
        where coalesce(question_count,-1) <> (select count(*) from questions q where q.resource_id=resources.id)""").rowcount
    c.commit()
    print('question_count 已回填', n, '卷')
    m = 0
    for rid, name, stage, grade in bad:
        new = '小学' if grade.startswith(('一','二','三','四','五','六')) and '年级' in grade else (
            '初中' if grade in ('七年级', '八年级', '九年级') else '高中')
        cur.execute('update resources set stage=? where id=?', (new, rid))
        m += 1
    c.commit()
    print('stage 已按 grade 修正', m, '卷')
else:
    print('（干跑，未写库）')
