# -*- coding: utf-8 -*-
import sqlite3, os, sys, zipfile, re, struct, collections, hashlib, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
MED=config.MEDIA_DIR
def parse_src(p):
    z=zipfile.ZipFile(p)
    rels=z.read('word/_rels/document.xml.rels').decode('utf-8','ignore')
    relmap=dict(re.findall(r'Id="(rId\d+)"[^>]*Target="media/([^"]+)"',rels))
    doc=z.read('word/document.xml').decode('utf-8','ignore')
    order=[relmap[e] for e in re.findall(r'r:embed="(rId\d+)"',doc) if relmap.get(e)]
    dims={}
    for n in z.namelist():
        if n.startswith('word/media/') and not n.endswith('/'):
            b=z.read(n); dims[os.path.basename(n)]=dim(b)
    return order,dims
def dim(b):
    if b[:8]==b'\x89PNG\r\n\x1a\n': return ('png',)+struct.unpack('>II',b[16:24])
    if b[:3]==b'\xff\xd8\xff': return ('jpg',0,0)
    if b[:4]==b'\xd7\xcd\xc6\x9a': return ('wmf',0,0)
    return ('other',0,0)
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=db.execute("""SELECT q.id,q.resource_id,q.images,q.stem,r.path,r.ext FROM questions q JOIN resources r ON q.resource_id=r.id WHERE q.txt_reason LIKE '%破图%' ORDER BY q.id""").fetchall()
def lib_list(rid):
    d=os.path.join(MED,str(rid)); out=[]
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            m=re.match(r'p\d+_(\d+)\.',f)
            if m: out.append((int(m.group(1)),f))
    return [f for _,f in sorted(out)]
catc=collections.Counter(); rows_out=[]
for q,rid,imgs,stem,p,ext in rows:
    if ext=='.doc':
        catc['SRC_DOC']+=1; rows_out.append((q,rid,'SRC_DOC','')); continue
    try:
        order,sdims=parse_src(p)
    except Exception as ex:
        catc['BADZIP']+=1; rows_out.append((q,rid,'BADZIP',str(ex)[:30])); continue
    lib=lib_list(rid)
    # 库内碎图（<=8px）
    tiny_lib=[]
    for f in lib:
        b=open(os.path.join(MED,str(rid),f),'rb').read(); d=dim(b)
        if d[0]=='png' and (d[1]<=8 or d[2]<=8): tiny_lib.append(f)
    # 按库 idx 对齐源 order
    def idx(f): return int(re.match(r'p\d+_(\d+)\.',f).group(1))
    states=[]
    for f in tiny_lib:
        i=idx(f)-1
        s=order[i] if 0<=i<len(order) else None
        sd=sdims.get(s) if s else None
        if sd is None: states.append('NA')
        elif sd[0]=='wmf': states.append('WMF')
        elif sd[0]=='png' and (sd[1]<=8 or sd[2]<=8): states.append('TINY')
        else: states.append('OK')
    if 'OK' in states: cat='SRC_HAS_OK'
    elif 'WMF' in states: cat='SRC_WMF'
    elif 'TINY' in states: cat='SRC_TINY'
    else: cat='SRC_NA'
    catc[cat]+=1; rows_out.append((q,rid,cat,'/'.join(states)))
print(catc)
for r in rows_out:
    if r[2] in ('SRC_HAS_OK','SRC_WMF','SRC_NA','BADZIP'): print(r)
db.close()
