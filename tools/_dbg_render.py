# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"E:\jin\netclass")
import app, sqlite3
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
for qid in (1740362, 1754879):
    r = con.execute("select resource_id rid, stem, images from questions where id=?", (qid,)).fetchone()
    rid, stem = r['rid'], r['stem']
    import json
    fn = json.loads(r['images'])[0]
    print("="*60); print("#%d rid=%d fn=%s" % (qid, rid, fn))
    print(" kind:", app._img_kind(rid, fn))
    print(" px:", app._img_px(rid, fn), " size(外框):", app._img_size(rid, fn))
    print(" line:", app._res_line_h(rid), " ink:", app._img_ink(rid, fn))
    print(" figure_hint:", app._figure_hint(stem), " 图数:", len(app.IMG_RE.findall(stem)))
    print(" html:", app.render_q(stem, rid))
con.close()
