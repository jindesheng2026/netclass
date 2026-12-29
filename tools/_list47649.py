import os, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
for q in c.execute("SELECT id, seq, qtype, stem FROM questions WHERE resource_id=47649 ORDER BY seq"):
    print("q%d seq%-3s %-5s %s" % (q["id"], q["seq"], q["qtype"], (q["stem"] or "").replace("\n","⏎")[:110]))
