# -*- coding: utf-8 -*-
import csv, glob, os, sqlite3, collections, random
ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export")
con = sqlite3.connect("file:%s/data/app.db?mode=ro" % ROOT, uri=True)
cs = [x for x in glob.glob(os.path.join(EXP, "outside_keep_del901_20*.csv")) if "bak" not in x]
rows = list(csv.DictReader(open(sorted(cs)[-1], encoding="utf-8-sig")))
print("删除集", len(rows), collections.Counter(r["reason"] for r in rows))

# 现存/池别
ph = ",".join("?" for _ in [r["qid"] for r in rows])
alive = con.execute(f"SELECT count(*) FROM questions WHERE id IN ({ph})", [r["qid"] for r in rows]).fetchone()[0]
outside = con.execute(f"SELECT count(*) FROM questions WHERE id IN ({ph}) AND pickable=0", [r["qid"] for r in rows]).fetchone()[0]
print("现存", alive, "池外", outside)

for reason in ("材料罗列/残片", "block:stem_has_ans"):
    rs = [r for r in rows if r["reason"] == reason]
    print("\n####", reason, len(rs))
    for r in random.sample(rs, min(10, len(rs))):
        d = con.execute("SELECT qtype,stem,answer,analysis FROM questions WHERE id=?", (r["qid"],)).fetchone()
        if not d: continue
        print(f"  qid={r['qid']} {d[0]} ans={repr((d[2] or '')[:14])}")
        print(f"    题干: {(d[1] or '')[:70]!r}")
        print(f"    解析: {(d[3] or '')[:40]!r}")
con.close()
