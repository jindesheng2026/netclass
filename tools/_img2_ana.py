import os, sys, re, sqlite3
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
import app as A
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
with A.app.test_request_context("/"):
    q = c.execute("SELECT * FROM questions WHERE id=1254155").fetchone()
    for f in ("answer", "analysis"):
        print("===", f)
        html = A.render_q(q[f] or "", q["resource_id"])
        for m in re.finditer(r'<img[^>]*src="([^"]+)"[^>]*style="([^"]*)"', html):
            print("   %-18s -> %s" % (m.group(1).split("/")[-1], m.group(2)[:70]))
    print("\n=== 卷预览页（paper）取该题 ===")
    print("paper 模板是否单独限宽：", any("q-stem" in l or "img" in l for l in open("templates/paper.html", encoding="utf-8").read().splitlines()))
