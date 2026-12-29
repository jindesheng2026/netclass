# -*- coding: utf-8 -*-
import sqlite3, csv, os, glob, collections, sys
ROOT = r"E:\jin\netclass"; sys.path.insert(0, ROOT)
EXP = os.path.join(ROOT, "data", "export")
con = sqlite3.connect("file:%s/data/app.db?mode=ro" % ROOT, uri=True)
c = list(csv.DictReader(open(sorted(glob.glob(os.path.join(EXP, "pool_count_*.csv")))[-1], encoding="utf-8-sig")))
ih = [r for r in c if r["flag"] == "img_head"][:3]
for r in ih:
    d = con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,images,coalesce(has_answer,0) FROM questions WHERE id=?", (r["qid"],)).fetchone()
    print(r["qid"], "load=", "None" if d is None else "ok", "images=", repr((d[8] or "")[:20]) if d else "")
