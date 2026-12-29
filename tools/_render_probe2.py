# -*- coding: utf-8 -*-
import sys, re, sqlite3, inspect
sys.path.insert(0, r"E:\jin\netclass")
sys.stdout.reconfigure(encoding="utf-8")
import app
print("签名:", inspect.signature(app.render_q))
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
for qid in (2769, 3118, 496, 2167, 2281, 2519, 12631, 25985, 2771, 1242868, 1295224, 1740362):
    q = c.execute("select stem,resource_id from questions where id=?", (qid,)).fetchone()
    with app.app.test_request_context("/"):
        html = app.render_q(q["stem"], q["resource_id"])
    tags = re.findall(r'<img[^>]+>', html or "")
    print("#%s -> %s" % (qid, " | ".join(re.sub(r'src="[^"]+"','src=…',t)[:90] for t in tags[:2]) or "无图"))
