import os, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
print("=== 卷 47649 答案里提到「如图」的题 ===")
for q in c.execute("SELECT id, seq, answer, images FROM questions WHERE resource_id=47649 ORDER BY seq"):
    a = q["answer"] or ""
    if any(k in a for k in ("如图", "标出", "画", "作图")):
        print("q%d seq%s ans尾=%r | 答案含IMG=%s | images=%s" % (q["id"], q["seq"], a[-46:].replace("\n","⏎"), "【IMG" in a, q["images"]))
