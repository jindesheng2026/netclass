# -*- coding: utf-8 -*-
"""显示在池 2 题被删的那一行"""
import sqlite3, sys
sys.path.insert(0, r'E:\jin\netclass\tools')
from _q_fix_r05d import is_notice, DB   # 复用判据
c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
for qid in (1666874, 1667613):
    r = c.execute("SELECT id,stem FROM questions WHERE id=?", (qid,)).fetchone()
    print('\n#%d' % qid)
    for l in r['stem'].split('\n'):
        if is_notice(l):
            print('  [将删] ' + l)
    print('  [保留尾巴] ' + r['stem'].split('\n')[-1][:100])
c.close()
