# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r"E:\jin\netclass")
import app, imgkind
rid = 26606
for fn in ["p26606_022.png","p26606_023.png","p26606_024.png","p26606_025.png","p26606_026.png"]:
    nm = app._media_name(fn)
    p = os.path.join(app.config.MEDIA_DIR, str(rid), nm)
    print(fn, "->", nm, "exists", os.path.exists(p), "size", os.path.getsize(p) if os.path.exists(p) else -1,
          "kind", app._img_kind(rid, fn), "px", app._img_px(rid, fn), "sz", app._img_size(rid, fn))
