# -*- coding: utf-8 -*-
"""把「如图」题里 <120px 的配图放大到 >=300px 宽（LANCZOS+锐化），原图备份"""
import os, csv, shutil, time
from PIL import Image, ImageFilter
MEDIA = r"E:\jin\netclass\data\media"
BAK = r"E:\jin\netclass\data\export\小图原图_20261206"
rows = list(csv.reader(open(r"E:\jin\netclass\data\export\小图_如图题_20261206.csv", encoding='utf-8-sig')))[1:]
import sqlite3, json
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
targets = []
for qid, rid, w, h in rows:
    if int(w) >= 120: continue
    r = con.execute("select images from questions where id=?", (int(qid),)).fetchone()
    try: imgs = json.loads(r['images'])
    except Exception: continue
    for x in imgs:
        fn = os.path.basename(x if isinstance(x, str) else (x.get('path') or ''))
        fp = os.path.join(MEDIA, rid, fn)
        if os.path.exists(fp) and fp.lower().endswith('.png'):
            targets.append((fp, rid, fn))
targets = sorted(set(targets))
print("待处理图片", len(targets), flush=True)
t0 = time.time(); ok = 0; skip = 0
for fp, rid, fn in targets:
    try:
        im = Image.open(fp)
        if im.mode in ('RGBA', 'LA', 'P'):
            im = im.convert('RGBA')
            bg = Image.new('RGB', im.size, 'white')
            bg.paste(im, mask=im.split()[-1]); im = bg
        else:
            im = im.convert('RGB')
        w, h = im.size
        if w >= 300: skip += 1; continue
        s = max(2, int(300 / float(w)) + 1)
        big = im.resize((w*s, h*s), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.2, percent=70, threshold=2))
        d = os.path.join(BAK, rid)
        os.makedirs(d, exist_ok=True)
        shutil.copy2(fp, os.path.join(d, fn))
        big.save(fp, optimize=True)
        ok += 1
    except Exception as e:
        print("跳过", fp, e)
print("放大 %d 张，跳过 %d 张，%.0f 秒" % (ok, skip, time.time()-t0))
con.close()
