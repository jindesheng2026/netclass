# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=600000')
    for qid,seq,st,op,an,al,pk in c.execute('select id,seq,stem,options,answer,analysis,pickable from questions where resource_id=734335 order by seq').fetchall():
        blob=(st or '')+' '+(op or '')+' '+(an or '')+' '+(al or '')
        if re.search(r'L\d',blob):
            print('qid=%s seq=%s pk=%s'%(qid,seq,pk))
            print('  题:',repr((st or '')[:200]))
            print('  答:',repr(an))
            print('  解:',repr((al or '')[:150]))
