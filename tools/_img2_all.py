import os, sys, re, sqlite3
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
import app as A
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
q = c.execute("SELECT * FROM questions WHERE id=1254155").fetchone()
with A.app.test_request_context("/"):
    for f in ("stem", "analysis"):
        html = A.render_q(q[f] or "", q["resource_id"])
        print("==========", f)
        for m in re.finditer(r'<img[^>]*src="([^"]+)"[^>]*style="([^"]*)"', html):
            print("  %-18s %s" % (m.group(1).split("/")[-1], m.group(2)))
