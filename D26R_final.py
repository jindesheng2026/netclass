# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, zipfile, hashlib, struct, csv, collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
MED=config.MEDIA_DIR
OUT=r'E:\jin\netclass\scratch\D26\D26R_回源分层.csv'
def dim(b):
    if b[:8]==b'\x89PNG\r\n\x1a\n': return ('png',)+struct.unpack('>II',b[16:24])
    if b[:3]==b'\xff\xd8\xff': return ('jpg',0,0)
    if b[:4]==b'\xd7\xcd\xc6\x9a': return ('wmf',0,0)
    return ('?',0,0)
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=db.execute("""SELECT q.id,q.resource_id,q.images,q.qtype,q.has_answer,q.stem,q.answer,r.path,r.ext FROM questions q JOIN resources r ON q.resource_id=r.id WHERE q.txt_reason LIKE '%破图%' ORDER BY q.id""").fetchall()
cache={}
def src_set(rid,p,ext):
    if rid in cache: return cache[rid]
    s={}
    if ext=='.docx':
        try:
            z=zipfile.ZipFile(p)
            for n in z.namelist():
                if n.startswith('word/media/') and not n.endswith('/'):
                    s[hashlib.md5(z.read(n)).hexdigest()]=1
        except Exception: s={'__err__':1}
    cache[rid]=s; return s
recs=[]; catc=collections.Counter()
for q,rid,imgs,qt,ha,stem,ans,p,ext in rows:
    if ext=='.doc':
        cat='DOC_LEGACY'; src='老.doc格式待转换'
    else:
        s=src_set(rid,p,ext)
        if '__err__' in s: cat='ZIP_ERR'; src='zip解析失败'
        else:
            states=[]
            for f in json.loads(imgs):
                fp=os.path.join(MED,str(rid),f)
                if not os.path.exists(fp): states.append('NOLIB'); continue
                b=open(fp,'rb').read(); d=dim(b); m=hashlib.md5(b).hexdigest()
                if d[0]=='png' and (d[1]<=8 or d[2]<=8):
                    states.append('TINY_SRC' if m in s else 'TINY_PH')
                else: states.append('OK')
            if 'TINY_PH' in states: cat='PLACEHOLDER'; src='6x6入库占位,源卷未命中,待人工对齐重抽'
            elif 'TINY_SRC' in states: cat='SRC_FRAG'; src='碎图md5命中源卷,源端即坏,重抽不可恢复'
            else: cat='OK_IMG'; src='位图在位'
    catc[cat]+=1
    recs.append([q,rid,qt,ha,cat,src,len(json.loads(imgs)),(stem or '').replace('\n',' ')[:120],(ans or '').replace('\n',' ')[:80]])
with open(OUT,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['qid','rid','qt','ha','cat','src_note','img_n','stem','ans']); w.writerows(recs)
print(catc,"总计",len(recs))
for r in recs:
    if r[4] in ('PLACEHOLDER','DOC_LEGACY','ZIP_ERR'): print(r[:7])
print("OUT",OUT)
db.close()
