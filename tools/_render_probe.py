# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0, r"E:\jin\netclass")
sys.stdout.reconfigure(encoding="utf-8")
import app
for qid in (2769, 3118, 496, 2167, 2281, 2519, 12631, 25985, 2771, 1242868, 1295224, 1740362):
    with app.app.test_request_context("/"):
        try:
            html = app.render_q(qid, 'stem') if hasattr(app, 'render_q') else ''
        except TypeError:
            html = app.render_q(qid)
    tags = re.findall(r'<img[^>]+>', html or "")
    print("#%s -> %s" % (qid, " | ".join(t[:110] for t in tags[:3]) or "无图"))
