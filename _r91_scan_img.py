# -*- coding: utf-8 -*-
import sqlite3, os, json, csv, re
os.chdir(r"E:\jin\netclass")
from PIL import Image
import config
c=sqlite3.connect(r"data/app.db",timeout=900000); c.row_factory=sqlite3.Row

def wmf_box(rid, fn):
    import struct
    base=os.path.splitext(fn)[0]
    d=os.path.join(config.MEDIA_DIR,str(rid))
    for e in ('.wmf','.emf'):
        p=os.path.join(d,base+e)
        if not os.path.exists(p): continue
        try:
            b=open(p,'rb').read(64)
            if e=='.wmf':
                if len(b)<22 or struct.unpack('<I',b[:4])[0]!=0x9AC6CDD7: continue
                l,t,r,bo,inch=struct.unpack('<hhhhh',b[6:16])
                if inch<=0: continue
                return ((r-l)*96//inch,(bo-t)*96//inch)
            else:
                if len(b)<40 or struct.unpack('<I',b[:4])[0]!=1: continue
                l,t,r,bo=struct.unpack('<iiii',b[24:40])
                return (int((r-l)*96/2540.0),int((bo-t)*96/2540.0))
        except Exception:
            continue
    return None

def px(rid,fn):
    p=os.path.join(config.MEDIA_DIR,str(rid),fn)
    if not os.path.exists(p): return None
    try:
        with Image.open(p) as im: return im.size
    except Exception: return None

rows=[]; n=0
for r in c.execute("SELECT id,resource_id,seq,qtype,stem,options,images FROM questions WHERE images<>'[]' AND images IS NOT NULL"):
    try: imgs=json.loads(r["images"] or "[]")
    except Exception: continue
    if not imgs: continue
    hit=[]
    for fn in imgs:
        size=px(r["resource_id"],fn)
        if not size: continue
        w,h=size
        if h<30: continue
        box=wmf_box(r["resource_id"],fn)
        ratio=w/float(h or 1)
        # D257 命中：宽扁 hw≥1.8；但 wmf 外框一行高(≤30)说明是行内短标签，被误放大
        if ratio>=1.8 and box and box[1]<=30:
            hit.append((fn,w,h,box))
    if hit:
        rows.append((r["id"],r["resource_id"],r["seq"],r["qtype"],len(hit),
                     "; ".join(f"{fn} {w}×{h} wmf{box}" for fn,w,h,box in hit)))
    n+=1
    if n%50000==0: print("scanned",n,"hit",len(rows))

print("total img questions",n,"候选题",len(rows))
out=r"data\export\行内短公式被放大候选_20261216.csv"
with open(out,"w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["id","rid","seq","qtype","图数","命中图"])
    w.writerows(rows)
print("->",out)
c.close()
