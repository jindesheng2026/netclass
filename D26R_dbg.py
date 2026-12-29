# -*- coding: utf-8 -*-
import sqlite3, os, sys, zipfile, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
r=db.execute("SELECT path,id FROM resources WHERE id=12492").fetchone()
z=zipfile.ZipFile(r[0])
rels=z.read('word/_rels/document.xml.rels').decode('utf-8','ignore')
relmap=dict(re.findall(r'Id="(rId\d+)"[^>]*Target="media/([^"]+)"',rels))
doc=z.read('word/document.xml').decode('utf-8','ignore')
paras=[]
for pm in re.findall(r'<w:p[ >].*?</w:p>',doc,re.S):
    t=''.join(re.findall(r'<w:t[^>]*>(.*?)</w:t>',pm,re.S))
    emb=[relmap.get(e) for e in re.findall(r'r:embed="(rId\d+)"',pm) if relmap.get(e)]
    paras.append((t,emb))
for i,(t,ii) in enumerate(paras):
    if '中和' in t or '胃酸' in t:
        print(i,repr(t[:80]),ii)
print("---库内题干---")
q=db.execute("SELECT stem,images FROM questions WHERE id=1594301").fetchone()
print(repr(q[0][:100]),q[1])
db.close()
