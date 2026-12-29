# -*- coding: utf-8 -*-
import sqlite3, os, sys, zipfile, re, struct, collections, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
def parse_docx(p):
    z=zipfile.ZipFile(p)
    rels=z.read('word/_rels/document.xml.rels').decode('utf-8','ignore')
    relmap=dict(re.findall(r'Id="(rId\d+)"[^>]*Target="media/([^"]+)"',rels))
    doc=z.read('word/document.xml').decode('utf-8','ignore')
    paras=[]
    for pm in re.findall(r'<w:p[ >].*?</w:p>',doc,re.S):
        txt=''.join(re.findall(r'<w:t[^>]*>(.*?)</w:t>',pm,re.S))
        emb=re.findall(r'r:embed="(rId\d+)"',pm)
        imgs=[relmap.get(e) for e in emb if relmap.get(e)]
        paras.append((txt,imgs))
    return z,paras
def pdim(b):
    if b[:8]==b'\x89PNG\r\n\x1a\n': return ('png',)+struct.unpack('>II',b[16:24])
    if b[:3]==b'\xff\xd8\xff': return ('jpg',0,0)
    if b[:4]==b'\xd7\xcd\xc6\x9a': return ('wmf',0,0)
    return ('other',0,0)
def norm(s): return re.sub(r'\s','',s or '')
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=db.execute("""SELECT q.id,q.resource_id,q.images,q.stem,q.options,q.answer,r.path,r.ext FROM questions q JOIN resources r ON q.resource_id=r.id WHERE q.txt_reason LIKE '%破图%' ORDER BY q.id""").fetchall()
catc=collections.Counter(); detail=[]
for q,rid,imgs,stem,opts,ans,p,ext in rows:
    if ext=='.doc':
        cat='DOC'; catc[cat]+=1; detail.append((q,rid,cat,'')); continue
    try:
        z,paras=parse_docx(p)
    except Exception as ex:
        cat='BADZIP'; catc[cat]+=1; detail.append((q,rid,cat,str(ex)[:30])); continue
    key=norm(re.sub(r'【IMG:[^】]*】','',stem))[:18]
    idx=None
    for i,(t,ii) in enumerate(paras):
        if key and key in norm(t): idx=i; break
    if idx is None:
        cat='NOMATCH'; catc[cat]+=1; detail.append((q,rid,cat,key[:14])); continue
    # 题块：定位段到【答案】/【解析】前
    block=[]
    for j in range(idx,min(len(paras),idx+12)):
        t,ii=paras[j]
        if j>idx and ('【答案】' in t or '【解析】' in t): break
        block+=ii
    dims=[]
    for n in block:
        try: dims.append((n,pdim(z.read('word/media/'+n))))
        except Exception: dims.append((n,('NA',)))
    kinds=[d[1][0] for d in dims]
    if any(d[1][0]=='png' and (d[1][1]<=8 or d[1][2]<=8) for d in dims): cat='SRC_TINY'
    elif 'wmf' in kinds: cat='SRC_WMF'
    elif 'png' in kinds or 'jpg' in kinds: cat='SRC_OK'
    else: cat='SRC_NOPIC'
    catc[cat]+=1; detail.append((q,rid,cat,','.join(kinds)))
print(catc)
for d in detail:
    if d[2] not in ('SRC_TINY','SRC_WMF'): print(d)
db.close()
