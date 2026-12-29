# -*- coding: utf-8 -*-
import sys, os, json
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    r=c.execute("""select q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,q.pickable,
                          rs.name,rs.grade
                   from questions q join resources rs on rs.id=q.resource_id where q.id=1724363""").fetchone()
    rid=r[0]
    print('rid',rid,'seq',r[1],'qtype',r[2],'pickable',r[8])
    print('卷:',r[9],'|',r[10])
    print('STEM:'); print(r[3]); print()
    print('OPTIONS:',r[4]); print('ANSWER:',repr(r[5]))
    print('ANALYSIS:',r[6][:150] if r[6] else None)
    print('IMAGES(字段):',r[7])
print()
try:
    from PIL import Image
except Exception as e:
    print('PIL 不可用',e)
    Image=None
mp=r'E:\jin\netclass\data\media\%d'%rid
print('媒体目录:',mp,os.path.isdir(mp))
if os.path.isdir(mp):
    for fn in sorted(os.listdir(mp)):
        p=os.path.join(mp,fn)
        sz=os.path.getsize(p)
        wh=''
        if Image:
            try:
                with Image.open(p) as im: wh='%dx%d'%im.size
            except Exception as e: wh='ERR'
        print('  ',fn,sz,'bytes',wh)
