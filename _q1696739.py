# -*- coding: utf-8 -*-
import sys, os, re
sys.path.insert(0,r'E:\jin\netclass')
import db
from PIL import Image
MED=r'E:\jin\netclass\data\media'
with db.db() as c:
    c.execute('PRAGMA busy_timeout=600000')
    r=c.execute('select q.id,q.resource_id,q.seq,q.stem,q.options,q.answer,q.analysis,q.images,q.pickable,q.txt_bad,r.name,r.subject,r.ext from questions q join resources r on r.id=q.resource_id where q.id=1696739').fetchone()
print('qid=%s rid=%s seq=%s | %s | %s pk=%s'%(r[0],r[1],r[2],r[10],r[11],r[8]))
print('[题干]',repr(r[3]))
print('[选项]',repr((r[4] or '')[:300]))
print('[答案]',repr(r[5]))
print('[解析]',repr((r[6] or '')[:250]))
print('[图]',r[7])
IMGS=re.findall(r'【IMG:([^】]+)】',(r[3] or '')+(r[4] or '')+(r[6] or ''))
for n in dict.fromkeys(IMGS):
    p=os.path.join(MED,str(r[1]),n)
    try:
        with Image.open(p) as im: print('  ',n,im.size,'%.1fKB'%(os.path.getsize(p)/1024))
    except Exception as e: print('  ',n,'缺',e)
