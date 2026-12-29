import os, sys, re, json, sqlite3
os.chdir(r"E:\jin\netclass")
sys.path.insert(0, r"E:\jin\netclass")
import app as A
conn = sqlite3.connect(r"data/app.db"); conn.row_factory = sqlite3.Row
ids = json.load(open(r"data\_ans_gap_A2.json", encoding="utf-8"))[:2]
for qid in ids:
    q = dict(conn.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone())
    rr = conn.execute("SELECT id, name FROM resources WHERE id=?", (q["resource_id"],)).fetchone()
    r = {"id": rr["id"], "name": rr["name"]}
    with A.app.test_request_context("/"):
        html = A.render_template("q_view.html", u={"name": "金老师"}, q=q, r=r, opts=[], sibs=[], hide_ans=False)
    txt = re.sub(r"<script[\s\S]*?</script>", "", html)
    txt = re.sub(r"<style[\s\S]*?</style>", "", txt)
    txt = re.sub(r"<[^>]+>", " ", txt).replace("&nbsp;", " ")
    txt = re.sub(r"[ \t]+", " ", txt)
    txt = re.sub(r"\n\s*\n+", "\n", txt).strip()
    print("=" * 20, "#%s" % qid)
    print(txt[-620:])
    print()
conn.close()
