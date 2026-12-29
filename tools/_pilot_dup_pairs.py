# -*- coding: utf-8 -*-
"""定位 37580 相邻重复到底是什么题"""
import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row

for rid in (37580, 40040):
    print('\n===== rid %d =====' % rid)
    qs = [(q['seq'], (q['stem'] or '').strip(), (q['options'] or '')[:40], (q['answer'] or '')[:20])
          for q in con.execute('SELECT seq,stem,options,answer FROM questions WHERE resource_id=? ORDER BY seq', (rid,))]
    print('库内 %d 题' % len(qs))
    prev = None
    pairs = 0
    for seq, s, o, a in qs:
        if prev and s == prev[1]:
            print('  相邻重复: seq%-3d==%-3d  %r' % (seq, prev[0], s[:52]))
            pairs += 1
        prev = (seq, s)
    print('  相邻相同 %d 对' % pairs)
    print('  --- 前 12 条 ---')
    for seq, s, o, a in qs[:12]:
        print('   %-3d %r | opt=%r | ans=%r' % (seq, s[:46], o, a))
