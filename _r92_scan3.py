# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, struct, csv, time
sys.path.insert(0, r"E:\jin\netclass")
import config
MEDIA=config.MEDIA_DIR
c=sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory=sqlite3.Row

def wmf_box(rid, fn):
    root,ext=os.path.splitext(fn); d=os.path.join(MEDIA,str(rid))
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

rows=c.execute("select id,resource_id,images from questions where images not in ('[]','') ").fetchall()
print("questions",len(rows),flush=True)
buckets={}; samples={}
def bucket(key):
    buckets[key]=buckets.get(key,0)+1; samples.setdefault(key,[])
n_obj=0; n_cand=0; t0=time.time()
for ri,r in enumerate(rows):
    rid=r["resource_id"]; qid=r["id"]
    try: imgs=json.loads(r["images"] or "[]")
    except Exception: continue
    for fn in imgs:
        box=wmf_box(rid,fn)
        if box is None: continue
        n_obj+=1
        bw,bh=box
        hw=bw/float(bh) if bh else 0
        # 复刻 D257 扁条条件（用外框比例代替位图比例）
        if bw<70 or bh<15 or hw<1.8: continue
        n_cand+=1
        if bw<50: key="w<50"
        elif bw<70: key="w50-69"
        elif bw<90: key="w70-89"
        elif bw<110: key="w90-109"
        else: key="w>=110"
        bucket(key)
        if len(samples[key])<12: samples[key].append((qid,rid,fn,bw,bh,round(hw,2)))
    if ri%100000==0: print("..",ri,round(time.time()-t0,1),flush=True)

print("wmf_objs",n_obj,"cand(扁条)",n_cand,flush=True)
for k in sorted(buckets): print(k,buckets[k],flush=True)
with open(r"E:\jin\netclass\data\export\_r92_wmf_buckets.csv","w",newline="",encoding="utf-8-sig") as f:
    wr=csv.writer(f); wr.writerow(["bucket","qid","rid","fn","box_w","box_h","hw"])
    for k,lst in samples.items():
        for s in lst: wr.writerow([k]+list(s))
print("done",flush=True)
