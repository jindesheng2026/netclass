# -*- coding: utf-8 -*-
"""B 类：解析塞进选项 —— 抽 20 条看选项结构，判可批性"""
import sys, json, re
sys.path.insert(0, r'E:\jin\netclass')
import db

MARK = re.compile(u'(【解答】|【详解】|【分析】|【点评】)')

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows = c.execute("select id,options,answer,qtype from questions where pickable=1 and (options like '%【解答】%' or options like '%【详解】%' or options like '%【分析】%')").fetchall()
    print('候选', len(rows))
    hit = 0
    for r in rows:
        try:
            ops = json.loads(r[1] or '[]')
        except Exception:
            continue
        idx = None
        for i, o in enumerate(ops):
            if MARK.search(o):
                idx = i
                break
        if idx is None:
            continue
        hit += 1
        if hit > 20:
            continue
        head = MARK.split(ops[idx])[0].strip()
        print('\n#%d %s ans=%s 选项数=%d 命中位=%s' % (r[0], r[3], (r[2] or '')[:12], len(ops), 'ABCDEFG'[idx]))
        for j, o in enumerate(ops):
            print('   %s: %s' % ('ABCDEFG'[j], o.replace('\n', ' ⏎ ')[:90]))
        print('   末项剥后残留:', head[:80] or '(空)')
    print('\n合计命中', hit)
