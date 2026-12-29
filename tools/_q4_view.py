import os, sys, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
for qid in (1879392, 2089764, 1851762):
    q = c.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone()
    if not q:
        print("### %s 不存在" % qid); continue
    r = c.execute("SELECT name, path, stage, grade, subject FROM resources WHERE id=?", (q["resource_id"],)).fetchone()
    print("=" * 22, "#%s" % qid)
    print("卷 #%s %s" % (q["resource_id"], r["name"] if r else ""))
    print("路径:", r["path"] if r else "")
    print("%s %s %s | seq=%s qtype=%s has_answer=%s pickable=%s txt_bad=%s cond_bad=%s" % (
        r["stage"], r["grade"], r["subject"], q["seq"], q["qtype"], q["has_answer"], q["pickable"], q["txt_bad"], q["cond_bad"]))
    print("--- STEM ---"); print(q["stem"])
    print("--- OPTIONS ---"); print(q["options"])
    print("--- ANSWER ---"); print(q["answer"])
    print("--- ANALYSIS ---"); print(q["analysis"])
    print()
