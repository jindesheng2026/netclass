# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0, r"E:\jin\netclass")
import db, app
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    stem = c.execute("select stem from questions where id=2109740").fetchone()[0]
print("px:", app._img_px(742728, "p742728_p6_q1.png"))
print("size:", app._img_size(742728, "p742728_p6_q1.png"))
print("kind:", app._img_kind(742728, "p742728_p6_q1.png"))
print("hint(全stem):", app._figure_hint(stem))
with app.app.test_request_context("/"):
    out = str(app.render_q(stem, 742728))
for m in re.finditer(r"<img[^>]*>", out):
    print(m.group(0)[:200])
