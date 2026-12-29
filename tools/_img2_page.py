import os, sys, re, sqlite3
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
import app as A
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
for qid in (1254155, 1260369):
    q = c.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone()
    r = c.execute("SELECT * FROM resources WHERE id=?", (q["resource_id"],)).fetchone()
    with A.app.test_request_context("/"):
        html = A.render_template("q_view.html", u={"name": "金老师"}, q=q, r=r, opts=[], sibs=[], hide_ans=False)
    styles = re.findall(r'<img[^>]*style="([^"]*)"', html)
    cnt = {}
    for s in styles:
        k = ("撑满" if "display:block" in s else
             "定高px" if re.search(r"height:\d+px", s) else
             "插图" if "max-height:min" in s else "行内em" if "em" in s else "其他")
        cnt[k] = cnt.get(k, 0) + 1
    print("#%s 页面 %d 张图 → %s" % (qid, len(styles), cnt))
    for m in re.finditer(r'<img[^>]*src="([^"]+)"[^>]*style="([^"]*)"', html):
        if "display:block" in m.group(2) or re.search(r"height:\d+px", m.group(2)):
            print("    %-18s %s" % (m.group(1).split("/")[-1], m.group(2)[:60]))
