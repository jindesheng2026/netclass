# -*- coding: utf-8 -*-
import sqlite3, os, sys, zipfile, re, struct
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
def parse_docx(p):
    z=zipfile.ZipFile(p)
    rels=z.read('word/_rels/document.xml.rels').decode('utf-8','ignore')
    relmap=dict(re.findall(r'Id="(rId\d+)"[^>]*Target="media/([^"]+)"',rels))
    doc=z.read('word/document.xml').decode('utf-8','ignore')
    paras=[]
    for pm in re.findall(r'<w:p[ >].*?</w:p>',doc,re.S):
        texts=re.findall(r'<w:t[^>]*>(.*?)</w:t>',pm,re.S)
        txt=''.join(texts)
        emb=re.findall(r'r:embed="(rId\d+)"',pm)
        imgs=[relmap.get(e) for e in emb if relmap.get(e)]
        paras.append((txt,imgs))
    return paras
def pdim(b):
    if b[:8]==b'\x89PNG\r\n\x1a\n': return struct.unpack('>II',b[16:24])
    if b[:3]==b'\xff\xd8\xff': return ('jpg',)
    return ('other',)
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
r=db.execute("SELECT path FROM resources WHERE id=19211").fetchone()
paras=parse_docx(r[0])
print("段落",len(paras))
z=zipfile.ZipFile(r[0])
for i,(t,imgs) in enumerate(paras):
    if '地球一小时' in t:
        for j in range(max(0,i-1),min(len(paras),i+3)):
            tt,ii=paras[j]
            ds=[]
            for n in ii:
                b=z.read('word/media/'+n); ds.append((n,pdim(b)))
            print(f" [{j}] {tt[:60]!r} imgs={ds}")
db.close()
