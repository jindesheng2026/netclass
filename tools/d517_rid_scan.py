# -*- coding: utf-8 -*-
import sqlite3, os, ast, glob
from PIL import Image

con = sqlite3.connect(r"file:E:\jin\netclass\data\app.db?mode=ro", uri=True)
con.row_factory = sqlite3.Row
MEDIA = r"E:\jin\netclass\data\media"

def show_dir(rid):
    d = os.path.join(MEDIA, str(rid))
    print("--- media rid=%s dir=%s exists=%s" % (rid, d, os.path.isdir(d)))
    if os.path.isdir(d):
        rows = []
        for fn in os.listdir(d):
            p = os.path.join(d, fn)
            if os.path.isfile(p):
                try:
                    im = Image.open(p); wh = im.size
                except Exception:
                    wh = "?"
                rows.append((fn, wh, os.path.getsize(p)))
        rows.sort()
        for fn, wh, sz in rows:
            print("   %-28s %s %d" % (fn, wh, sz))

for rid in (737207, 735091):
    show_dir(rid)

# 同 rid 内与 #1910536 题干前 30 字相似的题，看有无配对正确副本
print("=" * 90)
r = con.execute("SELECT * FROM questions WHERE id=1910536").fetchone()
stem_head = (r["stem"] or "")[:24].replace("\n", "")
print("target rid=%s head=%r" % (r["resource_id"], stem_head))
for q in con.execute("SELECT id,seq,qtype,stem,answer,analysis,pickable,images FROM questions WHERE resource_id=?", (r["resource_id"],)):
    sh = (q["stem"] or "")[:24].replace("\n", "")
    if stem_head[:12] in (q["stem"] or "") or "十全数" in (q["stem"] or ""):
        print("  DUP #%s seq=%s %s pickable=%s" % (q["id"], q["seq"], q["qtype"], q["pickable"]))
        print("     stem:", repr((q["stem"] or "")[:80]))
        print("     ans :", repr((q["answer"] or "")[:80]))
# 同 rid 全部题量与解析样态
print("rid 735091 题数:", con.execute("SELECT COUNT(*) c FROM questions WHERE resource_id=?", (r["resource_id"],)).fetchone()["c"])
con.close()
