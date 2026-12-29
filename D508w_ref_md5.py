# -*- coding: utf-8 -*-
import os,hashlib,sqlite3,sys
from PIL import Image
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
MED=os.path.join(ROOT,'data','media')
def info(p):
    if not os.path.exists(p): return None
    h=hashlib.md5(open(p,'rb').read()).hexdigest()
    im=Image.open(p); w,hh=im.size
    return (os.path.basename(p),w,hh,os.path.getsize(p),h)
# 27548 参考
refs=['p27548_p3_6.png','p27548_p18_5.png','p27548_p18_4.png','p27548_p3_7.png','p27548_p4_4.png','p27548_p18_6.png']
for f in refs:
    x=info(os.path.join(MED,'27548',f)); print('27548',x)
# rid6976 既往样本 1211930
c=sqlite3.connect(os.path.join(ROOT,'data','app.db'))
c.row_factory=sqlite3.Row
r=c.execute('SELECT images FROM questions WHERE id=1211930').fetchone()
print('1211930 images:',r['images'])
if r and r['images']:
    import re
    for f in re.findall(r'[^\s"\[\],]+\.png',r['images']):
        for sub in ('6976',''):
            x=info(os.path.join(MED,sub,f))
            if x: print('6976',x)
c.close()
