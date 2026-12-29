# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
L=re.compile(u'(故选\\s*[：:]\\s*[A-DＡ-Ｄ]|故答案为)')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,seq,stem,qtype,answer,analysis from questions where pickable=1").fetchall()
    hit=[x for x in rows if L.search(x[3] or '')]
    byr=collections.Counter(x[1] for x in hit)
    print('47 条涉及卷',len(byr))
    for rid,n in byr.most_common(10):
        tot=c.execute("select count(*) from questions where resource_id=? and pickable=1",[rid]).fetchone()[0]
        nm,subj,c.execute("select name,subject from resources where id=?",[rid]).fetchone()[:0] if False else None
        nm,subj=c.execute("select name,subject from resources where id=?",[rid]).fetchone()
        print('  r%d 命中%d 池内%d | %s | %s'%(rid,n,tot,(nm or '')[:44],subj))
    print()
    for qid,rid,seq,st,qt,ans,al in hit[:3]:
        print('--- q%d r%d s%d %s ans=%r'%(qid,rid,seq,qt,(ans or '')[:20]))
        print('STEM:',st[:300].replace('\n','⏎'))
        print('ANL :',(al or '')[:160].replace('\n','⏎'))
        print()
