import os, sys, re, sqlite3
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
import app as A
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
q = c.execute("SELECT * FROM questions WHERE id=1778520").fetchone()
r = c.execute("SELECT * FROM resources WHERE id=?", (q["resource_id"],)).fetchone()
with A.app.test_request_context("/"):
    html = A.render_template("q_view.html", u={"name": "金老师"}, q=dict(q), r=dict(r), opts=[], sibs=[], hide_ans=False)
txt = re.sub(r"<img[^>]*alt=\"\"[^>]*>", "[图]", html)
txt = re.sub(r"<img[^>]*src=\"[^\"]*/([^\"/]+)\"[^>]*>", r"[图:\1]", html)
txt = re.sub(r"<script.*?</script>", "", txt, flags=re.S)
txt = re.sub(r"<style.*?</style>", "", txt, flags=re.S)
txt = re.sub(r"<br\s*/?>", "\n", txt)
txt = re.sub(r"</(p|div|tr|li|h\d)>", "\n", txt)
txt = re.sub(r"</td>|</th>", " | ", txt)
txt = re.sub(r"<[^>]+>", "", txt)
txt = re.sub(r"\n{3,}", "\n\n", txt)
lines = [l.strip() for l in txt.split("\n") if l.strip()]
print("\n".join(lines))
