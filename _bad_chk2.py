# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
BAD=re.compile(u'[\\u9220-\\u92FF][\\u4e00-\\u9fff]')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for rid in (734382,732027,734392):
        rows=c.execute("select id,seq,stem,answer,analysis from questions where resource_id=? and pickable=1 and (stem like '%鈭%' or stem like '%鈻%' or analysis like '%鈭%' or analysis like '%鈻%' or answer like '%鈭%' or answer like '%鈻%')",[rid]).fetchall()
        print('='*50,'rid',rid)
        for qid,seq,st,an,al in rows:
            blob=(st or '')+' || '+(an or '')+' || '+(al or '')
            ms=BAD.findall(blob)
            if ms:
                m=BAD.search(blob)
                print(' qid=%s seq=%s n=%d'%(qid,seq,len(ms)))
                print('  旁:',blob[max(0,m.start()-45):m.end()+40].replace('\n',' '))
