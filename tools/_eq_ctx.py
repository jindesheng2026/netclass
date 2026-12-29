import sqlite3, fitz, re, os
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
for qid in (446316, 1152301):
    q = c.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone()
    print("=== qid=%s rid=%s seq=%s" % (qid, q["resource_id"], q["seq"]))
    print("  题:", repr(q["stem"])[:160])
    print("  答:", repr(q["answer"])[:160])
    print("  析:", repr(q["analysis"])[:160])
p = c.execute("SELECT path FROM resources WHERE id=56716").fetchone()[0]
doc = fitz.open(p)
for i in range(len(doc)):
    t = re.sub(r"\s+", " ", doc[i].get_text())
    m = re.finditer(r"\b10[．.]", t)
    for mm in m:
        print("[56716 p%d] %s" % (i+1, t[max(0,mm.start()-120):mm.start()+220]))
        break
doc.close()
