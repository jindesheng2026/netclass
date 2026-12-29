import os, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
for q in c.execute("SELECT id, seq, qtype, stem, answer, analysis, images FROM questions WHERE resource_id=47649 AND seq BETWEEN 22 AND 30 ORDER BY seq"):
    print("q%d seq%s %s imgs=%s" % (q["id"], q["seq"], q["qtype"], q["images"]))
    print("   STEM:", (q["stem"] or "").replace("\n","⏎")[:120])
    print("   ANS :", (q["answer"] or "").replace("\n","⏎")[:120])
    print("   ANA :", (q["analysis"] or "").replace("\n","⏎")[:80])
