# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r"E:\jin\netclass")
sys.stdout.reconfigure(encoding="utf-8")
import app
rid, fn = 14778, "p14778_031.png"
print("_img_px", app._img_px(rid, fn))
print("_img_size", app._img_size(rid, fn))
print("_img_ink", app._img_ink(rid, fn))
print("_res_line_h", app._res_line_h(rid))
q = None
import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
q = c.execute("select stem from questions where id=1242868").fetchone()
print("figure_hint:", app._figure_hint(q["stem"]))
print("img count:", len(app.IMG_RE.findall(q["stem"])))
