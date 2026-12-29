# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in (1241652,1241653,1241663):
        st,op,al=c.execute("select stem,options,analysis from questions where id=?",[qid]).fetchone()
        print('='*20,'q%d'%qid)
        print('STEM:',(st or '')[:260].replace('\n','|'))
        print('OPT :',(op or '')[:200])
        print('ANL :',(al or '')[:260].replace('\n','|'))
