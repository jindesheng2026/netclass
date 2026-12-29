# -*- coding: utf-8 -*-
"""D455 快版统计：近方小几何图被 923 档误压公式的误伤面。
改进：SQL 先滤带图题；按卷 scandir 一次性读头尺寸入字典；wmf 只查同名+flag；不跑墨迹/彩色。"""
import sqlite3, os, sys, time, struct, csv, re
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
import app, config

t0=time.time()
c=sqlite3.connect(r"data\app.db",timeout=900); c.execute("PRAGMA busy_timeout=900000")
rows=c.execute("""SELECT id,resource_id,stem,analysis FROM questions
 WHERE pickable=1 AND images IS NOT NULL AND images<>'' AND images<>'[]'""").fetchall()
print("带图题:",len(rows),"SQL %.1fs"%(time.time()-t0))

def head_size(path, ext):
    try:
        with open(path,'rb') as f:
            b=f.read(32)
        if ext=='.png' and b[:8]==b'\x89PNG\r\n\x1a\n':
            w,h=struct.unpack('>II', b[16:24]); return (w,h)
        if ext=='.jpg' or ext=='.jpeg':
            f2=open(path,'rb'); f2.read(2)
            while True:
                mk=f2.read(2)
                if len(mk)<2: break
                while mk[0]!=0xFF: mk=f2.read(2)
                m=mk[1]
                if m in (0xC0,0xC2,0xC4,0xC6,0xC8,0xCA,0xCC,0xCE):
                    f2.read(3); h,w=struct.unpack('>HH',f2.read(4)); f2.close(); return (w,h)
                ln=struct.unpack('>H',f2.read(2))[0]; f2.seek(ln-2,1)
            f2.close()
    except Exception:
        pass
    return None

# 按 rid 聚簇
byrid={}
for qid,rid,stem,ana in rows:
    byrid.setdefault(rid,[]).append((qid,stem,ana))

cand=[]
wmf_names=set()
flag_dir=os.path.join(config.DATA_DIR,'flag_formula')
for rid, items in byrid.items():
    d=os.path.join(config.MEDIA_DIR,str(rid))
    size_map={}; wmf_map=set()
    if os.path.isdir(d):
        for e in os.scandir(d):
            if not e.is_file(): continue
            base,ext=os.path.splitext(e.name)
            ext=ext.lower()
            if ext in ('.wmf','.emf'):
                wmf_map.add(base)
            elif ext in ('.png','.jpg','.jpeg'):
                hs=head_size(e.path,ext)
                if hs is None:
                    try:
                        with Image.open(e.path) as im: hs=im.size
                    except Exception: hs=(0,0)
                size_map[e.name]=hs
    flag=None
    flag_path=os.path.join(flag_dir,str(rid))
    if os.path.exists(flag_path):
        try: flag=open(flag_path,'r',encoding='utf-8').read(1)=='1'
        except Exception: flag=None
    for qid,stem,ana in items:
        for field,txt in (("stem",stem),("analysis",ana)):
            if not txt: continue
            for m in app.IMG_RE.finditer(txt):
                fn=m.group(1); name=app._media_name(fn)
                root=os.path.splitext(name)[0]
                pw,ph=size_map.get(name,(0,0))
                if not pw or not ph: continue
                ratio=ph/float(pw)
                if not (pw<120 and 55<=ph<110 and 0.45<=ratio<=1.6): continue
                hint=app._figure_hint(txt)
                isf=(root in wmf_map) and (flag is True)
                before=app.IMG_RE.sub('',txt[:m.start()]).strip()
                after=app.IMG_RE.sub('',txt[m.end():]).strip()
                alone=(not before or not after)
                cand.append((qid,rid,field,pw,ph,round(ratio,2),hint,isf,alone,name))

print("扫描完成 %.1fs"%(time.time()-t0))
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
print("台账已写")
for x in real[:30]:
    print(f" #{x[0]} rid{x[1]} {x[2]} {x[3]}x{x[4]} r{x[5]} {x[9]}")
c.close()
