# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, struct, csv
sys.path.insert(0, r"E:\jin\netclass")
import config
MEDIA=config.MEDIA_DIR
c=sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory=sqlite3.Row

def png_head(p):
    try:
        with open(p,'rb') as f: b=f.read(26)
        if b[:8]!=b'\x89PNG\r\n\x1a\n': return (0,0)
        w,h=struct.unpack('>II', b[16:24]); return (w,h)
    except Exception: return (0,0)

def wmf_box(rid, fn):
    root,ext=os.path.splitext(fn)
    d=os.path.join(MEDIA,str(rid))
    for e in ('.wmf','.emf'):
        p=os.path.join(d,root+e)
        if not os.path.exists(p): continue
        try:
            b=open(p,'rb').read(64)
            if e=='.wmf':
                if len(b)<22 or struct.unpack('<I',b[:4])[0]!=0x9AC6CDD7: continue
                l,t,r,bo,inch=struct.unpack('<hhhhh',b[6:16])
                if inch<=0: continue
                w,h=(r-l)*96//inch,(bo-t)*96//inch
            else:
                if len(b)<40 or struct.unpack('<I',b[:4])[0]!=1: continue
                l,t,r,bo=struct.unpack('<iiii',b[24:40])
                w,h=int((r-l)*96/2540.0),int((bo-t)*96/2540.0)
            if w>=4 and h>=4: return (w,h)
        except Exception: continue
    return None

def resolve_png(rid,fn):
    root,ext=os.path.splitext(fn)
    if ext.lower()=='.png': return os.path.join(MEDIA,str(rid),fn)
    p=os.path.join(MEDIA,str(rid),root+'.png')
    return p if os.path.exists(p) else None

rows=c.execute("select id,resource_id,images from questions where images not in ('[]','') ").fetchall()
print("questions",len(rows),flush=True)
buckets={}; samples={}
def bucket(key):
    buckets[key]=buckets.get(key,0)+1; samples.setdefault(key,[])
n_img=0; n_cand=0
for ri,r in enumerate(rows):
    rid=r["resource_id"]; qid=r["id"]
    try: imgs=json.loads(r["images"] or "[]")
    except Exception: continue
    for fn in imgs:
        n_img+=1
        box=wmf_box(rid,fn)
        p=resolve_png(rid,fn)
        w,h=png_head(p) if p else (0,0)
        if w<70 or h<30: continue
        hw=w/float(h) if h else 0
        if hw<1.8: continue
        n_cand+=1
        if box is None:
            key="no_wmf"+("_small" if w<200 else "_large")
        else:
            bw=box[0]
            key="wmf_w<60" if bw<60 else "wmf_w60-79" if bw<80 else "wmf_w80-109" if bw<110 else "wmf_w>=110"
        bucket(key)
        if len(samples[key])<10: samples[key].append((qid,rid,fn,w,h,box))
    if ri%100000==0: print("..",ri,flush=True)

print("total_imgs",n_img,"d257_candidates",n_cand,flush=True)
for k in sorted(buckets): print(k,buckets[k],flush=True)
with open(r"E:\jin\netclass\data\export\_r92_d257_buckets.csv","w",newline="",encoding="utf-8-sig") as f:
    wr=csv.writer(f); wr.writerow(["bucket","qid","rid","fn","px_w","px_h","wmf"])
    for k,lst in samples.items():
        for s in lst: wr.writerow([k]+list(s))
print("samples written",flush=True)
