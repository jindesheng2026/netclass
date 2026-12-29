# -*- coding: utf-8 -*-
"""留档 4,371 复核：现存/池别/答案/解析/图落地分布，逐档抽样题面。"""
import sqlite3, csv, os, glob, collections, json, random
ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export")
MEDIA = os.path.join(ROOT, "data", "media")
con = sqlite3.connect("file:%s/data/app.db?mode=ro" % ROOT, uri=True)
cs = [x for x in glob.glob(os.path.join(EXP, "outside_keep_20*.csv")) if "final" not in x and "bak" not in x]
rows = list(csv.DictReader(open(sorted(cs)[-1], encoding="utf-8-sig")))
by = collections.defaultdict(list)
for r in rows: by[r["kind"]].append(r)

print("总", len(rows))
stat = collections.Counter()
for kind, rs in by.items():
    alive = outside = noans = noanl = noland = 0
    for r in rs:
        d = con.execute("SELECT pickable,coalesce(has_answer,0),answer,analysis,images FROM questions WHERE id=?", (r["qid"],)).fetchone()
        if not d: continue
        alive += 1
        if d[0] == 0: outside += 1
        if not (d[2] or "").strip(): noans += 1
        if not (d[3] or "").strip(): noanl += 1
        try:
            imgs = json.loads(d[4] or "[]")
            if imgs and not any(os.path.exists(os.path.join(MEDIA, str(r["rid"]), str(x))) for x in imgs): noland += 1
        except Exception: pass
    print(f"\n{kind} 清单{len(rs)} 现存{alive} 池外{outside} 无答案{noans} 无解析{noanl} 图未落地{noland}")

print("\n===== 各档抽样题面 =====")
for kind, rs in by.items():
    print("\n####", kind)
    for r in random.sample(rs, min(3, len(rs))):
        d = con.execute("SELECT qtype,stem,options,answer,analysis,images FROM questions WHERE id=?", (r["qid"],)).fetchone()
        if not d: continue
        print(f"  qid={r['qid']} {d[0]} ans={repr((d[3] or '')[:16])}")
        print(f"    题干: {(d[1] or '')[:70]!r}")
        print(f"    解析: {(d[4] or '')[:50]!r}")
con.close()
