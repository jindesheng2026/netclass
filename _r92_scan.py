# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, struct, csv
sys.path.insert(0, r"E:\jin\netclass")
import config
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
MEDIA=config.MEDIA_DIR
c=sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory=sqlite3.Row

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

def png_size(rid, fn):
    p=os.path.join(MEDIA,str(rid),fn if fn.lower().endswith('.png') else os.path.splitext(fn)[0]+'.png')
    try:
        with Image.open(p) as im: return im.size
    except Exception: return (0,0)

rows=c.execute("select id,resource_id,images from questions where images not in ('[]','') ").fetchall()
print("questions",len(rows))

buckets={}  # key -> count
samples={}
def bucket(key):
    buckets[key]=buckets.get(key,0)+1
    samples.setdefault(key,[])

n_img=0; n_cand=0
for r in rows:
    rid=r["resource_id"]; qid=r["id"]
    try: imgs=json.loads(r["images"] or "[]")
    except Exception: continue
    for fn in imgs:
        n_img+=1
        w,h=png_size(rid,fn)
        if w<70 or h<30: continue
        hw=w/float(h) if h else 0
        if hw<1.8: continue
        n_cand+=1
        box=wmf_box(rid,fn)
        if box is None:
            key="no_wmf" + ("_small" if w<200 else "_large")
        else:
            bw=box[0]
            if bw<60: key="wmf_w<60"
            elif bw<80: key="wmf_w60-79"
            elif bw<110: key="wmf_w80-109"
            else: key="wmf_w>=110"
        bucket(key)
        if len(samples[key])<8:
            samples[key].append((qid,rid,fn,w,h,box))

print("total_imgs",n_img,"d257_candidates",n_cand)
for k in sorted(buckets): print(k,buckets[k])

with open(r"E:\jin\netclass\data\export\_r92_d257_buckets.csv","w",newline="",encoding="utf-8-sig") as f:
    wr=csv.writer(f); wr.writerow(["bucket","qid","rid","fn","px_w","px_h","wmf"])
    for k,lst in samples.items():
        for s in lst: wr.writerow([k]+list(s))
print("samples written")
