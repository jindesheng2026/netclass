import os, sys, re, sqlite3
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
import app as A
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
with A.app.test_request_context("/"):
    for qid in (1254155, 1260369):
        q = c.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone()
        print("=" * 70); print("#%s 卷%s" % (qid, q["resource_id"]))
        html = A.render_q(q["stem"], q["resource_id"])
        for m in re.finditer(r'<img[^>]*src="([^"]+)"[^>]*style="([^"]*)"', html):
            print("   %-22s -> %s" % (m.group(1).split("/")[-1], m.group(2)))
