# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
BAD=re.compile(u'[\\u9200-\\u93ff][\\u4e00-\\u9fff]')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    samp={}
    for rid in (13502,13509,12785,729887,730263,28060):
        r=c.execute("select q.id,q.seq,q.stem,q.analysis,r.subject from questions q join resources r on r.id=q.resource_id where q.resource_id=? and q.pickable=1",[rid]).fetchall()
        for qid,seq,st,al,subj in r:
            m=BAD.search((st or '')+' '+ (al or ''))
            if m and rid not in samp:
                blob=(st or '')+' || '+(al or '')
                samp[rid]=(subj,) and ((st or '')+' || '+(al or ''), m)
                print('== rid%s %s qid%s seq%s'%(rid,subj,qid,seq))
                print('   ',samp[rid][0][max(0,m.start()-40):m.end()+40].replace('\n',' '))
                # 该卷全部合成字
                ms=collections.Counter(BAD.findall(blob))
                print('    本卷字:',list(ms.items())[:8])
