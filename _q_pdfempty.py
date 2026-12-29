# -*- coding: utf-8 -*-
import sys, re, os
sys.path.insert(0,r'E:\jin\netclass')
import db
from PIL import Image
IMG=re.compile(r'【IMG:([^】]*)】')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.stem,q.answer,q.analysis,q.images,r.name from questions q join resources r on r.id=q.resource_id where q.pickable=1 and r.ext='.pdf'").fetchall()
    for qid,rid,seq,st,an,al,imgs,nm in rows:
        if re.sub(r'\s+','',IMG.sub('',st or ''))!='': continue
        fns=IMG.findall(st or '')
        sz=[]
        for fn in fns:
            p=r'E:\jin\netclass\data\media\%d\%s'%(rid,fn)
            if os.path.exists(p):
                im=Image.open(p); sz.append('%dx%d'%im.size)
            else: sz.append('缺')
        print('q%d rid%d s%-3d %-32s img=%s %s | ans=%s'%(qid,rid,seq,(nm or '')[:30],fns,sz,(an or '')[:20]))
