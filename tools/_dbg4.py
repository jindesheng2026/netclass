# -*- coding: utf-8 -*-
import sys, re, sqlite3
sys.path.insert(0, r"E:\jin\netclass"); sys.stdout.reconfigure(encoding="utf-8")
import app
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
row = c.execute("select * from questions where id=?", (12631,)).fetchone()
s = row["stem"]; rid = row["resource_id"]
with app.app.app.test_request_context("/"):
    print("图片数", len(app.IMG_RE.findall(s)), "MID_SCALE", app.MID_SCALE)
    for fn in app.IMG_RE.findall(s):
        print(" ", fn, "px=", app._img_px(rid, fn), "size=", app._img_size(rid, fn))
    html = app.render_q(s, rid)
    for m in re.finditer(r"<img[^>]+>", html):
        print("HTML:", m.group(0)[:170])
