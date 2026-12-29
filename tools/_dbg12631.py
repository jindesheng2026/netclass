# -*- coding: utf-8 -*-
import sys, re, json
sys.path.insert(0, r"E:\jin\netclass"); sys.stdout.reconfigure(encoding="utf-8")
import app
con = app.db
row = con.qone("select * from questions where id=?", (12631,))
s = row["stem"]
print("图片数", len(app.IMG_RE.findall(s)))
for fn in app.IMG_RE.findall(s):
    print(" ", fn, "px=", app._img_px(row["resource_id"], fn), "size=", app._img_size(row["resource_id"], fn),
          "kind=", app._img_kind(row["resource_id"], fn), "ink=", app._img_ink(row["resource_id"], fn))
html = app.render_q(s, row["resource_id"])
for m in re.finditer(r"<img[^>]+>", html):
    print("HTML:", m.group(0)[:160])
print("MID_SCALE", app.MID_SCALE)
