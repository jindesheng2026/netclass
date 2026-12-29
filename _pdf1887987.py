# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0,r'E:\jin\netclass')
os.environ['PARSE_QEDGE']='1'; os.environ['PARSE_SECT']='1'
import db, parser
with db.db() as c:
    c.execute('PRAGMA busy_timeout=600000')
    r=c.execute('select id,path,name,ext,subject,grade from resources where id=734335').fetchone()
res=parser.parse_resource({'id':r[0],'path':r[1],'name':r[2],'ext':r[3],'subject':r[4],'grade':r[5]})
print('status',res[0],'题数',len(res[1] or []))
for i,q in enumerate(res[1] or [],1):
    s=q.get('stem') or ''
    if 'ax' in s and ('x2' in s or '²' in s):
        print('--- 新题',i,repr(s[:130]))
        print('    答案',repr((q.get('answer') or '')[:40]))
