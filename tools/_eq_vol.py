import sqlite3, fitz, re
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
for rid in (56716, 8001, 15600, 31793):
    r = c.execute("SELECT id, name, path, ext FROM resources WHERE id=?", (rid,)).fetchone()
    print("卷%s %s | ext=%s" % (rid, r["name"][:50], r["ext"]))
    print("   ", r["path"])
    if r["ext"] == ".pdf":
        try:
            doc = fitz.open(r["path"])
            n = len(doc)
            txtlen = sum(len(doc[i].get_text()) for i in range(min(n, 3)))
            print("     PDF 页数 %d，前3页文本 %d 字" % (n, txtlen))
            doc.close()
        except Exception as e:
            print("     !! 打开失败", e)
