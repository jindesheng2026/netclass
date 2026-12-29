# -*- coding: utf-8 -*-
"""扫「解题思路/方法块混入题干」与「选项里塞解析/图标记」两类"""
import sys, json, re
sys.path.insert(0, r'E:\jin\netclass')
import db

import io
io_open = io.open

# A 讲义方法块关键词
BLOCK_KW = [u'解题技巧提炼', u'解题方法提炼', u'方法提炼', u'解题思路', u'思路点拨',
            u'解题策略', u'方法总结', u'知识要点', u'考点提炼', u'题型归纳']

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')

    print('== A: stem 含讲义方法块关键词 ==')
    tot = 0
    for kw in BLOCK_KW:
        n = c.execute("select count(*) from questions where pickable=1 and stem like ?", ('%' + kw + '%',)).fetchone()[0]
        print('  %s : %d' % (kw, n))
        tot += n

    # 只统计含「解题技巧提炼」或「解题思路」两主词
    nA = c.execute("select count(*) from questions where pickable=1 and (stem like '%解题技巧提炼%' or stem like '%解题思路%' or stem like '%解题方法提炼%' or stem like '%方法提炼%')").fetchone()[0]
    print('  主判据合计:', nA)

    print('\n== B: options 含解析痕迹 ==')
    nB = 0
    sampleB = []
    rows = c.execute("select id,options,answer from questions where pickable=1 and options like '%\"%解：%' or pickable=1 and options like '%故选：%'").fetchall()
    print('  粗筛:', len(rows))
    for r in rows:
        try:
            ops = json.loads(r[1] or '[]')
        except Exception:
            continue
        for i, o in enumerate(ops):
            if (u'解：' in o) or (u'故选' in o) or (u'【分析】' in o) or (u'【详解】' in o) or (u'【解答】' in o):
                nB += 1
                if len(sampleB) < 6:
                    sampleB.append((r[0], 'ABCD'[i], o[:100]))
                break
    print('  命中题数:', nB)
    for s in sampleB:
        print('   #%d opt%s: %s' % s)

    print('\n== C: options 含 【IMG: ==')
    nC = 0
    sampleC = []
    rows = c.execute("select id,options from questions where pickable=1 and options like '%【IMG:%'").fetchall()
    for r in rows:
        try:
            ops = json.loads(r[1] or '[]')
        except Exception:
            continue
        for i, o in enumerate(ops):
            if u'【IMG:' in o:
                nC += 1
                if len(sampleC) < 6:
                    sampleC.append((r[0], 'ABCD'[i], o[:100]))
                break
    print('  命中题数:', nC)
    for s in sampleC:
        print('   #%d opt%s: %s' % s)
