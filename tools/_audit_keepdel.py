# -*- coding: utf-8 -*-
import csv, glob, os, collections, random, sqlite3, sys
ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export")
con = sqlite3.connect("file:%s/data/app.db?mode=ro" % ROOT, uri=True)
cs = [x for x in glob.glob(os.path.join(EXP, "outside_keep_del_20*.csv")) if "bak" not in x]
rows = list(csv.DictReader(open(sorted(cs)[-1], encoding="utf-8-sig")))
print("DEL", len(rows))
reason = collections.Counter()
by_kind = collections.defaultdict(collections.Counter)
for r in rows:
    for part in r["reason"].split("; "):
        if part.startswith("block:"):
            for f in part[6:].split("/"): by_kind[r["kind"]][f] += 1
        reason[part] += 1
print("\n原因计数:")
for k, n in reason.most_common(): print("  ", k, n)
print("\n各档 block flag:")
for k, c in by_kind.items(): print("  ", k, dict(c))

print("\n===== K_MAT DEL 抽样 =====")
mat = [r for r in rows if r["kind"] == "KEEP_K_MAT"]
for r in random.sample(mat, min(6, len(mat))):
    d = con.execute("SELECT qtype,stem,answer,analysis FROM questions WHERE id=?", (r["qid"],)).fetchone()
    print(f"\n qid={r['qid']} {d[0]} flags={r['flags']} ans={repr((d[2] or '')[:14])}")
    print("   题干:", (d[1] or "")[:80])
    print("   解析:", (d[3] or "")[:50])
con.close()
