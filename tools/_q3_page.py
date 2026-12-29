import os, sys, re, sqlite3
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
import app as A
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
for qid in (1942494, 1963576, 1949706):
    q = c.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone()
    r = c.execute("SELECT * FROM resources WHERE id=?", (q["resource_id"],)).fetchone()
    with A.app.test_request_context("/"):
        html = A.render_template("q_view.html", u={"name": "金老师"}, q=dict(q), r=dict(r), opts=[], sibs=[], hide_ans=False)
    txt = re.sub(r"<script.*?</script>|<style.*?</style>", "", html, flags=re.S)
    txt = re.sub(r"<br\s*/?>", "\n", txt)
    txt = re.sub(r"</(p|div|tr|li|h\d)>", "\n", txt)
    txt = re.sub(r"</td>|</th>", " | ", txt)
    txt = re.sub(r"<table[^>]*>", "[表]", txt)
    txt = re.sub(r"</table>", "[/表]", txt)
    txt = re.sub(r"<[^>]+>", "", txt)
    lines = [l.strip() for l in txt.split("\n") if l.strip()]
    # 只截题目主体
    try:
        i = lines.index([l for l in lines if l.startswith("题库 #")][0])
    except Exception:
        i = 0
    body = lines[i:i+40]
    print("=" * 18, "#%s" % qid)
    print("\n".join(body))
    print()
