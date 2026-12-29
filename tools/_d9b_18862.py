# -*- coding: utf-8 -*-
"""看同源卷 31795 的两道题（18862/18863）结构，判断怎么切"""
import os, sys, re, sqlite3
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
for qid in (18862, 18863):
    s = con.execute("SELECT stem FROM questions WHERE id=?", (qid,)).fetchone()[0]
    print('\n===== id', qid, '长', len(s), '图', s.count('【IMG:'))
    for kw in ('解:', '解：', '第61天', '第63天', '第64天'):
        p = s.find(kw)
        if p >= 0:
            print('  %-6s @%d' % (kw, p))
    # 打印 解 附近
    p = max(s.find('解:'), s.find('解：'))
    if p >= 0:
        print('  解开:', re.sub(r'【IMG:[^】]+】', '〔图〕', s[p:p + 80]).replace('\n', ' '))
    print('  头 120:', re.sub(r'【IMG:[^】]+】', '〔图〕', s[:120]).replace('\n', ' '))
    print('  尾 150:', re.sub(r'【IMG:[^】]+】', '〔图〕', s[-150:]).replace('\n', ' '))
con.close()
