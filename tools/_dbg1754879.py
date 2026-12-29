# -*- coding: utf-8 -*-
import sys, sqlite3, json
sys.path.insert(0, r"E:\jin\netclass")
import app
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
r = con.execute("select resource_id rid, stem, options, images from questions where id=1754879").fetchone()
print("stem 图标记:", app.IMG_RE.findall(r['stem']))
print("options:", (r['options'] or '')[:300])
print("images:", r['images'])
for fn in json.loads(r['images']):
    print(fn, "kind=%s px=%s size=%s" % (app._img_kind(r['rid'], fn), app._img_px(r['rid'], fn), app._img_size(r['rid'], fn)))
print("line:", app._res_line_h(r['rid']), "| 题干 figure_hint:", app._figure_hint(r['stem']))
con.close()
