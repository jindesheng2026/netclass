# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
POW=re.compile(r'([a-z])(\d{1,2})(?=[+\-*/=÷⋅×）)]|$|\s)')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,seq,stem,options,analysis from questions where resource_id=14666 order by seq").fetchall()
    print('该卷题数',len(rows))
    n=0
    for qid,seq,st,op,al in rows:
        hits=POW.findall((st or '')+(op or '')+(al or ''))
        if hits:
            n+=1
            if n<=6: print('  q%d s%d %s'%(qid,seq,hits[:8]))
    print('该卷含字母+数字形态的题',n)
