# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import app
q=__import__('db')
with q.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    row=c.execute('select stem,resource_id from questions where id=1253397').fetchone()
stem,rid=row
with app.app.test_request_context('/'):
    h=app.render_q(stem, rid)
imgs=re.findall(r'<img[^>]*>', h)
print('img 数',len(imgs))
for i in imgs: print(i)
print('--- 前 200 字正文 ---')
print(re.sub(r'<[^>]+>','|',h)[:220])
for n in ('p16645_062.png','p16645_064.png','p16645_065.png'):
    p='data/media/%s/%s'%(rid,n)
    try: print(n,'px',app._img_px('%s'%p),'size',app._img_size('%s'%p),'kind',app._img_kind('%s'%p),'formula',app._wmf_is_formula(rid,n))
    except Exception as e: print(n,'err',e)
