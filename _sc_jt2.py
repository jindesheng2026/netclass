# -*- coding: utf-8 -*-
import sys, json, re, collections
sys.path.insert(0, r'E:\jin\netclass')
import db

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')

    print('== A 抽样：解题技巧提炼 ==')
    rows = c.execute("select id,substr(stem,1,260) from questions where pickable=1 and stem like '%解题技巧提炼%' limit 6").fetchall()
    for r in rows:
        print('\n #%d' % r[0])
        print('  ' + (r[1] or '').replace('\n', ' ⏎ '))

    print('\n\n== A 抽样：解题思路 ==')
    rows = c.execute("select id,substr(stem,1,260) from questions where pickable=1 and stem like '%解题思路%' limit 8").fetchall()
    for r in rows:
        print('\n #%d' % r[0])
        print('  ' + (r[1] or '').replace('\n', ' ⏎ '))

    print('\n\n== A 抽样：方法总结 / 解题策略 ==')
    rows = c.execute("select id,substr(stem,1,220) from questions where pickable=1 and (stem like '%方法总结%' or stem like '%解题策略%') limit 6").fetchall()
    for r in rows:
        print('\n #%d' % r[0])
        print('  ' + (r[1] or '').replace('\n', ' ⏎ '))

    print('\n\n== B 分布：解析塞进第几个选项 ==')
    rows = c.execute("select id,options from questions where pickable=1 and options like '%【解答】%' or pickable=1 and options like '%【详解】%' or pickable=1 and options like '%【分析】%'").fetchall()
    cnt = collections.Counter()
    n = 0
    for r in rows:
        try:
            ops = json.loads(r[1] or '[]')
        except Exception:
            continue
        for i, o in enumerate(ops):
            if (u'【解答】' in o) or (u'【详解】' in o) or (u'【分析】' in o):
                cnt[(len(ops), 'ABCDEFG'[i] if i < 7 else '?')] += 1
                n += 1
                break
    print('  总命中', n)
    for k, v in cnt.most_common(12):
        print('   选项数=%d 位置=%s : %d' % (k[0], k[1], v))
