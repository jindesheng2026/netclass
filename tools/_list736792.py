import os, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
for q in c.execute("SELECT id, seq, qtype, length(stem) L, stem, answer FROM questions WHERE resource_id=736792 ORDER BY seq"):
    print("q%-9d seq%-3s %-5s L=%-4d %s" % (q["id"], q["seq"], q["qtype"], q["L"], (q["stem"] or "").replace("\n","⏎")[:90]))
    print("        ANS:", (q["answer"] or "").replace("\n","⏎")[:70])
