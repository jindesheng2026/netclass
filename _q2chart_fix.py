# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
import db

S1 = ('下表是某校七至九年级某月课外兴趣小组的活动时间统计表，其中各年级同一兴趣小组每次活动时间相同．（活动次数为自然数）\n'
      '| | 课外小组活动总时间/h | 文艺小组活动次数/次 | 科技小组活动次数/次 |\n'
      '| 七年级 | 12.5 | 4 | 3 |\n'
      '| 八年级 | 11 | 4 | 2 |\n'
      '| 九年级 | 7 | m | n |\n'
      '则m+n = __________．')

S2 = ('车间里有五台车床同时出现故障．已知第一台至第五台修复的时间如下表：\n'
      '| 车床代号 | A | B | C | D | E |\n'
      '| 修复时间（分钟） | 16 | 6 | 30 | 5 | 9 |\n'
      '若每台车床停产一分钟造成经济损失 10 元，修复后即可投入生产，现只有一名修理工，且每次只\n'
      '能修理一台车床，则下列三个修复车床的顺序：①D → B → E → A→C ；②D → A→C → E → B ；\n'
      '③C → A→ E → B → D 中，经济损失最少的是_______（填序号），最少为_________元．')

PATCH = {2138581: dict(stem=S1), 1843501: dict(stem=S2)}
APPLY = '--apply' in sys.argv

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    if APPLY:
        c.execute('create table if not exists _q2chart_bak as select * from questions where 0')
        for qid in PATCH:
            c.execute('insert into _q2chart_bak select * from questions '
                      'where id=? and id not in (select id from _q2chart_bak)', (qid,))
        c.commit()
        print('备份 _q2chart_bak 行数 =', c.execute('select count(*) from _q2chart_bak').fetchone()[0])
    for qid, f in PATCH.items():
        old = c.execute('select stem from questions where id=?', (qid,)).fetchone()[0]
        print('=' * 90)
        print('#' + str(qid), 'old len', len(old), '-> new len', len(f['stem']))
        if APPLY:
            c.execute('update questions set stem=? where id=?', (f['stem'], qid))
    if APPLY:
        c.commit()
        print('已提交', len(PATCH), '题')
    else:
        print('(dry)')
