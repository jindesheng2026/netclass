# -*- coding: utf-8 -*-
import sqlite3, csv, glob, os, collections
ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export")
con = sqlite3.connect("file:%s/data/app.db?mode=ro" % ROOT, uri=True)
cands = [x for x in glob.glob(os.path.join(EXP, "outside_del_20*.csv"))
         if not any(k in x for k in ("keep", "final", "bak"))]
d = list(csv.DictReader(open(sorted(cands)[-1], encoding="utf-8-sig")))
print("删除档", len(d), dict(collections.Counter(r["kind"] for r in d)))
by = collections.defaultdict(list)
for r in d: by[r["kind"]].append(r)
for kind in ["DEL_EMBED_BARE", "DEL_D_PLACEHOLDER"]:
    print("\n########", kind, len(by[kind]))
    for r in by[kind]:
        x = con.execute("SELECT qtype,stem,options,answer,analysis,images,coalesce(has_answer,0) FROM questions WHERE id=?", (r["qid"],)).fetchone()
        if not x: print(r["qid"], "已删"); continue
        qt, st, op, an, al, im, ha = x
        print("\nqid=%s %s ha=%s" % (r["qid"], qt, ha))
        print("  题干:", repr((st or "")[:90]))
        print("  选项:", repr((op or "")[:50]))
        print("  答案:", repr((an or "")[:35]))
        print("  解析:", repr((al or "")[:60]))
        print("  图:", repr((im or "")[:30]))
con.close()
