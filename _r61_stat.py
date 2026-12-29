# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
import app

c=sqlite3.connect(r"data\app.db",timeout=900); c.execute("PRAGMA busy_timeout=900000")
rows=c.execute("""SELECT q.id,q.resource_id,q.stem,q.analysis FROM questions q
 WHERE q.pickable=1""").fetchall()

cand=[]
for qid,rid,stem,ana in rows:
    for field,txt in (("stem",stem),("analysis",ana)):
        if not txt: continue
        for m in app.IMG_RE.finditer(txt):
            fn=m.group(1)
            try: pw,ph=app._img_px(rid,fn)
            except Exception: continue
            if not pw or not ph: continue
            ratio=ph/float(pw)
            if pw<120 and 55<=ph<110 and 0.45<=ratio<=1.6:
                hint=app._figure_hint(txt)
                isf=app._wmf_is_formula(rid, app._media_name(fn))
                before=app.IMG_RE.sub('',txt[:m.start()]).strip()
                after=app.IMG_RE.sub('',txt[m.end():]).strip()
                alone=(not before or not after)
                cand.append((qid,rid,field,pw,ph,round(ratio,2),hint,isf,alone,fn))

print("近方小图候选:",len(cand))
print("有如图hint:",sum(1 for x in cand if x[6]))
print("独占一行:",sum(1 for x in cand if x[8]))
print("hint+独占:",sum(1 for x in cand if x[6] and x[8]))
print("wmf公式:",sum(1 for x in cand if x[7]))
real=[x for x in cand if x[6] and x[8] and not x[7]]
print("真几何候选(非wmf+hint+独占):",len(real))
import csv
with open(r"data\export\近方小图候选_20261216.csv","w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["题id","卷id","字段","w","h","h/w","hint","wmf公式","独占","文件"])
    w.writerows(cand)
for x in real[:25]:
    print(f" #{x[0]} rid{x[1]} {x[2]} {x[3]}x{x[4]} r{x[5]} {x[9]}")
c.close()
