# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
IMG=re.compile(r'【IMG:([^】]*)】')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in (85206,85515,88919,176401,1266072):
        st,al=c.execute("select stem,analysis from questions where id=?",[qid]).fetchone()
        print('='*16,'q%d'%qid)
        for lab,t in (('stem',st or ''),('anl',al or '')):
            if t.count('【IMG:')==len(IMG.findall(t)): continue
            print(' [%s] 原文:'%lab, t[:300].replace('\n','⏎'))
            print('   正常匹配:',IMG.findall(t)[:6])
