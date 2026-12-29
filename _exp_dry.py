# -*- coding: utf-8 -*-
import sys, os, re
sys.path.insert(0,r'E:\jin\netclass')
os.environ['PARSE_QEDGE']='1'; os.environ['PARSE_SECT']='1'
import db, parser
with db.db() as c:
    c.execute('PRAGMA busy_timeout=600000')
    r=c.execute('select id,path,name,ext,subject,grade from resources where id=735578').fetchone()
res=parser.parse_resource(dict(r) if hasattr(r,'keys') else {'id':r[0],'path':r[1],'name':r[2],'ext':r[3],'subject':r[4],'grade':r[5]})
st,qs,msg=res[0],res[1],res[2]
print('status',st,'题数',len(qs) if qs else 0,msg)
for i,q in enumerate((qs or [])[:60],1):
    s=q.get('stem') or ''
    if 'ax' in s or 'bx' in s or 'm2' in s or 'n2' in s:
        print('--',i,repr(s[:110]))
