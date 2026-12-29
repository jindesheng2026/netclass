import os, sys, re, json, sqlite3
os.chdir(r"E:\jin\netclass")
sys.path.insert(0, r"E:\jin\netclass")
import app as A
conn = sqlite3.connect(r"data/app.db"); conn.row_factory = sqlite3.Row

for qid in (1859701, 1859664):
    q = dict(conn.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone())
    rr = conn.execute("SELECT id, name FROM resources WHERE id=?", (q["resource_id"],)).fetchone()
    print("=" * 20, "#%s" % qid, rr["name"][:30] if rr else "")
    print("STEM:", q["stem"])
    print("IMGS:", q["images"])
    print("ANS :", (q["answer"] or "")[:120])
    print("ANA :", (q["analysis"] or "")[:300])
    print()

q = dict(conn.execute("SELECT * FROM questions WHERE id=?", (1859701,)).fetchone())
rr = conn.execute("SELECT id, name FROM resources WHERE id=?", (q["resource_id"],)).fetchone()
r = {"id": rr["id"], "name": rr["name"]}
try:
    opts = json.loads(q.get("options") or "[]")
except Exception:
    opts = []
with A.app.test_request_context("/"):
    html = A.render_template("q_view.html", u={"name": "金老师"}, q=q, r=r, opts=opts, sibs=[], hide_ans=False)
txt = re.sub(r"<script[\s\S]*?</script>", "", html)
txt = re.sub(r"<style[\s\S]*?</style>", "", txt)
txt = re.sub(r"<[^>]+>", " ", txt).replace("&nbsp;", " ")
txt = re.sub(r"[ \t]+", " ", txt)
txt = re.sub(r"\n\s*\n+", "\n", txt).strip()
print("=" * 20, "页面验收 #1859701")
print(txt[-700:])
conn.close()
