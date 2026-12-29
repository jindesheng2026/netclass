import sys, os, json, numpy as np
from PIL import Image
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
import app
def col_segs(rid, fn):
    p = os.path.join(app.config.MEDIA_DIR, str(rid), app._media_name(fn))
    a = np.array(Image.open(p).convert("L"))
    dark = (a<200).sum(axis=0)
    cols = dark > max(1, a.shape[0]*0.004)
    segs, run = 0, False
    for v in cols:
        if v and not run: segs+=1; run=True
        elif not v: run=False
    return segs, a.shape[1], float(cols.mean())
d = json.load(open(r"E:\jin\netclass\data\_q12_fig.json", encoding="utf-8"))
known_formula = {12631,88393,91615}   # α=37 AB⊥CD ABC-DEF
known_fig = {21489,130347,132226}     # 漫画 福娃 表格电路
extra = [(1895507,734535,"p734535_p46_3.png")]
for qid,rid,fn,w,h,ratio,ink in d[:12]:
    cs, cw, cm = col_segs(rid, fn)
    tag = "公式" if qid in known_formula else ("示意" if qid in known_fig else "?")
    print(f"{qid:8d} {tag} colsegs={cs:3d} colfill={cm:.2f} rowfill={ink} {fn}")
for qid,rid,fn in extra:
    cs,cw,cm = col_segs(rid,fn)
    print(f"{qid:8d} 本题 colsegs={cs:3d} colfill={cm:.2f} {fn}")
