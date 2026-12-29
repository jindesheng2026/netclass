import os, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
q = c.execute("SELECT q.*, r.name, r.subject, r.grade, r.path FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.id=1927688").fetchone()
if not q: print("没有这题"); raise SystemExit
print("卷", q["resource_id"], q["subject"], q["grade"], "seq", q["seq"], "type", q["qtype"])
print("卷名", q["name"]); print("路径", q["path"])
print("\nSTEM:\n", (q["stem"] or "").replace("\n","⏎"))
print("\nOPTIONS:\n", (q["options"] or "").replace("\n","⏎"))
print("\nANSWER:", repr(q["answer"]), "has_answer", q["has_answer"])
print("\nANALYSIS:\n", (q["analysis"] or "").replace("\n","⏎")[:700])
print("\n图:", q["images"], "txt_bad", q["txt_bad"], q["txt_reason"])
