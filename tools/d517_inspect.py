# -*- coding: utf-8 -*-
import sqlite3, os, ast, sys
from PIL import Image

con = sqlite3.connect(r"file:E:\jin\netclass\data\app.db?mode=ro", uri=True)
con.row_factory = sqlite3.Row
MEDIA = r"E:\jin\netclass\data\media"

qids = [int(x) for x in sys.argv[1:]] or [1780561, 1910536]
for qid in qids:
    r = con.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone()
    if not r:
        print("#", qid, "NOT FOUND"); continue
    print("=" * 90)
    print("#%d rid=%s seq=%s qtype=%s pickable=%s" % (qid, r["resource_id"], r["seq"], r["qtype"], r["pickable"]))
    print("STEM  :", repr(r["stem"]))
    print("ANSWER:", repr(r["answer"]))
    print("ANAL  :", repr((r["analysis"] or "")[:220]))
    print("OPTS  :", repr((r["options"] or "")[:160]))
    print("IMAGES:", repr(r["images"]))
    try:
        imgs = ast.literal_eval(r["images"] or "[]")
    except Exception:
        imgs = []
    for fn in imgs:
        p = os.path.join(MEDIA, str(r["resource_id"]), fn)
        if os.path.exists(p):
            try:
                im = Image.open(p)
                print("  IMG %s size=%s bytes=%d" % (fn, im.size, os.path.getsize(p)))
            except Exception as e:
                print("  IMG", fn, "ERR", e)
        else:
            print("  IMG", fn, "MISSING", p)
con.close()
