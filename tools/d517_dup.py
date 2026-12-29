# -*- coding: utf-8 -*-
import sqlite3, os, ast
from PIL import Image
con = sqlite3.connect(r"file:E:\jin\netclass\data\app.db?mode=ro", uri=True)
con.row_factory = sqlite3.Row
MEDIA = r"E:\jin\netclass\data\media"

for qid in (1910536, 2188715, 1910539):
    r = con.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone()
    if not r: continue
    print("=" * 90)
    print("#%d rid=%s seq=%s %s pickable=%s" % (qid, r["resource_id"], r["seq"], r["qtype"], r["pickable"]))
    print("STEM  :", repr(r["stem"]))
    print("ANSWER:", repr(r["answer"]))
    print("ANAL  :", repr((r["analysis"] or "")[:260]))
    print("IMAGES:", repr(r["images"]))
    try: imgs = ast.literal_eval(r["images"] or "[]")
    except Exception: imgs = []
    for fn in imgs:
        p = os.path.join(MEDIA, str(r["resource_id"]), fn)
        if os.path.exists(p):
            try:
                im = Image.open(p); print("   IMG", fn, im.size, os.path.getsize(p))
            except Exception as e: print("   IMG", fn, "ERR", e)
        else:
            print("   IMG", fn, "MISSING")
# stem 里出现的 p47_1 标记是否在磁盘
d = os.path.join(MEDIA, "735091")
print("--- p47 files ---")
for fn in os.listdir(d):
    if "p47" in fn:
        print("  ", fn)
con.close()
