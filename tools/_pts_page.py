import os, sys, re, json, sqlite3
os.chdir(r"E:\jin\netclass")
# 语法检查（去 BOM）
src = open("app.py", encoding="utf-8-sig").read()
import ast
ast.parse(src)
print("app.py 语法 OK")
sys.path.insert(0, r"E:\jin\netclass")
import app as A
conn = sqlite3.connect(r"data/app.db"); conn.row_factory = sqlite3.Row
for qid in (366240, 1587515, 1427778):
    q = dict(conn.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone())
    q["tag_list"] = json.loads(q.get("points") or "[]")
    rr = conn.execute("SELECT id, name FROM resources WHERE id=?", (q["resource_id"],)).fetchone()
    r = {"id": rr["id"], "name": rr["name"]}
    with A.app.test_request_context("/"):
        html = A.render_template("q_view.html", u={"name": "金老师"}, q=q, r=r, opts=[], sibs=[], hide_ans=False)
    txt = re.sub(r"<script[\s\S]*?</script>", "", html)
    txt = re.sub(r"<style[\s\S]*?</style>", "", txt)
    txt = re.sub(r"<[^>]+>", " ", txt).replace("&nbsp;", " ")
    txt = re.sub(r"[ \t]+", " ", txt)
    txt = re.sub(r"\n\s*\n+", "\n", txt).strip()
    m = re.search(r"知识点：[\s\S]{0,180}", txt)
    print("=== #%s" % qid, "|", (m.group(0).replace("\n"," ") if m else "未显示知识点"))
conn.close()
