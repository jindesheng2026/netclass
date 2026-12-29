# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print('_cyc_bak', c.execute('select count(*) from _cyc_bak').fetchone()[0], '_sin2_bak', c.execute('select count(*) from _sin2_bak').fetchone()[0])
    for p in (r'E:\jin\netclass\data\export\循环小数记号_修复_20261214.csv', r'E:\jin\netclass\data\export\sin平方上标_修复_20261214.csv'):
        print(os.path.basename(p), os.path.exists(p), os.path.getsize(p) if os.path.exists(p) else 0)
    print('残留循环点', c.execute("select count(*) from questions where pickable=1 and (stem like '%^(⋅)%' or stem like '%^(·)%' or stem like '%^(•)%')").fetchone()[0])
    for qid in (1729850,1927763,1258452,1893629,1716677):
        r=c.execute('select stem,answer,analysis from questions where id=?',[qid]).fetchone()
        print('---',qid)
        print('  STEM',(r[0] or '').replace('\n','\\n')[:240])
        print('  ANS ',(r[1] or '')[:60].replace('\n','\\n'))
        print('  ANL ',(r[2] or '').replace('\n','\\n')[:240])
