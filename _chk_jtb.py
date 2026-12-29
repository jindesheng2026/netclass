# -*- coding: utf-8 -*-
"""B 类落库核对 + 22 条跳过形态"""
import sys, json, re
sys.path.insert(0, r'E:\jin\netclass')
import db

MARK = re.compile(u'(【解答】|【详解】|【分析】|【点评】)')

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    n = c.execute('select count(*) from _qjtb_bak').fetchone()[0]
    print('备份 _qjtb_bak', n)

    cols = [d[0] for d in c.execute('select * from _qjtb_bak limit 0').description]
    bak = c.execute('select * from _qjtb_bak').fetchall()
    diff = {}
    for b in bak:
        r = c.execute('select * from questions where id=?', (b[cols.index('id')],)).fetchone()
        if not r:
            continue
        for k in ('stem', 'options', 'answer', 'analysis', 'images', 'qtype', 'pickable'):
            if k in cols and (b[cols.index(k)] or '') != (r[cols.index(k)] or ''):
                diff[k] = diff.get(k, 0) + 1
    print('diff:', diff)

    # 选项是否还有标记
    left = c.execute("select count(*) from questions where pickable=1 and (options like '%【解答】%' or options like '%【详解】%' or options like '%【分析】%')").fetchone()[0]
    print('残余 options 含标记:', left)

    print('\n== 抽样 5 条修后 ==')
    ids = c.execute('select id from _qjtb_bak limit 5').fetchall()
    for (qid,) in ids:
        r = c.execute('select id,options,analysis from questions where id=?', (qid,)).fetchone()
        print('\n #%d' % r[0])
        print('  opts:', (r[1] or '')[:200])
        print('  anl :', (r[2] or '').replace('\n', ' ⏎ ')[:120])

    print('\n== 22 条跳过形态 ==')
    rows = c.execute("select id,resource_id,qtype,options,answer,analysis from questions where pickable=1 "
                     "and (options like '%【解答】%' or options like '%【详解】%' or options like '%【分析】%')").fetchall()
    cnt = 0
    for r in rows:
        cnt += 1
        if cnt > 22:
            break
        print('\n #%d %s ans=%s' % (r[0], r[2], (r[4] or '')[:16]))
        print('  opts:', (r[3] or '')[:240])
        print('  anl :', (r[5] or '').replace('\n', ' ⏎ ')[:80])
    print('\n残余合计', cnt)
    print('池内', c.execute('select count(*) from questions where pickable=1').fetchone()[0])
