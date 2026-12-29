import os, sys, re, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
for qid in (725508, 1207547, 820403, 1358891, 144200):
    q = c.execute("SELECT id, resource_id, seq, stem, analysis FROM questions WHERE id=?", (qid,)).fetchone()
    r = c.execute("SELECT name, path, ext, subject, grade FROM resources WHERE id=?", (q["resource_id"],)).fetchone()
    print("#%s 卷%s | %s | %s %s %s" % (qid, q["resource_id"], r["name"], r["subject"], r["grade"], r["ext"]))
    print("   path:", r["path"])
    print("   seq=%s stem=%s" % (q["seq"], (q["stem"] or "").replace("\n"," ")[:60]))
    print("   ana=", (q["analysis"] or "").replace("\n"," ")[:60])
    print()
