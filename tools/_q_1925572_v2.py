import os, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
q = c.execute("SELECT * FROM questions WHERE id=1925572").fetchone()
print("卷", q["resource_id"], q["qtype"], "| 字段:", [k for k in q.keys()])
print("\nSTEM:\n", (q["stem"] or "").replace("\n","⏎"))
print("\nANSWER:", q["answer"])
print("\nANALYSIS:\n", (q["analysis"] or "").replace("\n","⏎")[:900])
