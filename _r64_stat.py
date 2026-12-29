# -*- coding: utf-8 -*-
"""D455 快版统计 v2：scandir 只列名；头读取仅对准题目文本引用到的图；不跑墨迹/彩色。"""
import sqlite3, os, sys, time, struct, csv, json
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
import app, config

t0=time.time()
c=sqlite3.connect(r"data\app.db",timeout=900); c.execute("PRAGMA busy_timeout=900000")
rows=c.execute("""SELECT id,resource_id,stem,analysis FROM questions
 WHERE pickable=1 AND images IS NOT NULL AND images<>'' AND images<>'[]'""").fetchall()
print("带图题:",len(rows),"SQL %.1fs"%(time.time()-t0),flush=True)

def head_size(path, ext):
    try:
        with open(path,'rb') as f: b=f.read(32)
        if ext=='.png' and b[:8]==b'\x89PNG\r\n\x1a\n':
            return struct.unpack('>II', b[16:24])
        if ext in ('.jpg','.jpeg'):
            f2=open(path,'rb'); f2.read(2)
            while True:
                mk=f2.read(2)
                if len(mk)<2: break
                while mk and mk[0]!=0xFF: mk=f2.read(2)
                if len(mk)<2: break
                m=mk[1]
                if m in (0xC0,0xC2,0xC4,0xC6,0xC8,0xCA,0xCC,0xCE):
                    f2.read(3); h,w=struct.unpack('>HH',f2.read(4)); f2.close(); return (w,h)
                ln=struct.unpack('>H',f2.read(2))[0]; f2.seek(ln-2,1)
            f2.close()
    except Exception:
        pass
    return None

byrid={}
for qid,rid,stem,ana in rows:
    byrid.setdefault(rid,[]).append((qid,stem,ana))
print("涉及卷:",len(byrid),"%.1fs"%(time.time()-t0),flush=True)

cand=[]; opened=0; missing=0
flag_dir=os.path.join(config.DATA_DIR,'flag_formula')
for gi,(rid,items) in enumerate(byrid.items()):
    d=os.path.join(config.MEDIA_DIR,str(rid))
    entry={}; wmf_map=set()
    if os.path.isdir(d):
        for e in os.scandir(d):
            if not e.is_file(): continue
            base,ext=os.path.splitext(e.name); ext=ext.lower()
            if ext in ('.wmf','.emf'): wmf_map.add(base)
            else: entry[e.name]=ext
    flag_path=os.path.join(flag_dir,str(rid)); flag=None
    if os.path.exists(flag_path):
        try: flag=open(flag_path,'r',encoding='utf-8').read(1)=='1'
        except Exception: flag=None
    for qid,stem,ana in items:
        for field,txt in (("stem",stem),("analysis",ana)):
            if not txt: continue
            for m in app.IMG_RE.finditer(txt):
                fn=m.group(1); name=app._media_name(fn); ext=os.path.splitext(name)[1].lower()
                if name not in entry: missing+=1; continue
                hs=head_size(os.path.join(d,name),ext); opened+=1
                if hs is None:
                    try:
                        with Image.open(os.path.join(d,name)) as im: hs=im.size
                    except Exception: hs=(0,0)
                pw,ph=hs
                if not pw or not ph: continue
                ratio=ph/float(pw)
                if not (pw<120 and 55<=ph<110 and 0.45<=ratio<=1.6): continue
                hint=app._figure_hint(txt)
                root=os.path.splitext(name)[0]
                isf=(root in wmf_map) and (flag is True)
                before=app.IMG_RE.sub('',txt[:m.start()]).strip()
                after=app.IMG_RE.sub('',txt[m.end():]).strip()
                alone=(not before or not after)
                cand.append((qid,rid,field,pw,ph,round(ratio,2),hint,isf,alone,name))
    if gi%5000==0:
        print("  进度 %d/%d 卷 opened=%d 候选=%d %.0fs"%(gi,len(byrid),opened,len(cand),time.time()-t0),flush=True)

print("扫描完成 %.1fs 引用open=%d 缺图=%d"%(time.time()-t0,opened,missing),flush=True)
print("近方小图候选:",len(cand))
print("  有如图hint:",sum(1 for x in cand if x[6]))
print("  独占一行:",sum(1 for x in cand if x[8]))
print("  hint+独占:",sum(1 for x in cand if x[6] and x[8]))
print("  wmf公式:",sum(1 for x in cand if x[7]))
real=[x for x in cand if x[6] and x[8] and not x[7]]
print("  真几何候选(非wmf+hint+独占):",len(real))
with open(r"data\export\近方小图候选_20261216.csv","w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["题id","卷id","字段","w","h","h/w","hint","wmf公式","独占","文件"])
    w.writerows(cand)
for x in real[:30]:
    print(f" #{x[0]} rid{x[1]} {x[2]} {x[3]}x{x[4]} r{x[5]} {x[9]}")
c.close()
