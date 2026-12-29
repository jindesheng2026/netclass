# -*- coding: utf-8 -*-
import sqlite3, os, sys, zipfile, re, struct
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
r=db.execute("SELECT id,path FROM resources WHERE id=19211").fetchone()
p=r[1]; print("path",p, os.path.exists(p))
z=zipfile.ZipFile(p)
print([n for n in z.namelist() if 'media' in n][:40])
rels=z.read('word/_rels/document.xml.rels').decode('utf-8','ignore')
relmap=dict(re.findall(r'Id="(rId\d+)"[^>]*Target="media/([^"]+)"',rels))
doc=z.read('word/document.xml').decode('utf-8','ignore')
# 找题干关键词位置
i=doc.find('地球一小时')
print("idx",i)
seg=doc[max(0,i-1500):i+1500]
embeds=re.findall(r'r:embed="(rId\d+)"',seg)
print("seg embeds",[(e,relmap.get(e)) for e in embeds])
# 源 media 尺寸
for n in sorted(x for x in z.namelist() if x.startswith('word/media/') and not x.endswith('/')):
    b=z.read(n)
    if b[:8]==b'\x89PNG\r\n\x1a\n':
        w,h=struct.unpack('>II',b[16:24])
        print(" ",os.path.basename(n),w,h,len(b))
db.close()
