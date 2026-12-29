import os, json, sqlite3
os.chdir(r"E:\jin\netclass")
rows = json.load(open(r"data\_ans_var.json", encoding="utf-8"))
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
for r in rows:
    if r["ans"].strip() not in ("k", "H", "G", "BC", "AC", "AB", "x y z"): continue
    q = c.execute("SELECT id, resource_id, seq, qtype, stem, answer, analysis FROM questions WHERE id=?", (r["qid"],)).fetchone()
    print("="*70)
    print("q%d 卷%d seq%s %s | ans=%r 解析答案=%r" % (q["id"], q["resource_id"], q["seq"], q["qtype"], q["answer"], r["ana"]))
    print(" STEM:", (q["stem"] or "")[:150].replace("\n","⏎"))
    print(" 解析尾:", (q["analysis"] or "")[-160:].replace("\n","⏎"))
