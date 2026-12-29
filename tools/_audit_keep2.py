# -*- coding: utf-8 -*-
import csv, glob, os, collections, random, sqlite3, sys
ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export")
con = sqlite3.connect("file:%s/data/app.db?mode=ro" % ROOT, uri=True)
def load(pat):
    cs = [x for x in glob.glob(os.path.join(EXP, pat)) if "bak" not in x]
    return list(csv.DictReader(open(sorted(cs)[-1], encoding="utf-8-sig")))
rescue = load("outside_keep_rescue_20*.csv"); dele = load("outside_keep_del_20*.csv")
print("RESCUE", len(rescue), "DEL", len(dele))
tag = collections.Counter(r["reason"].split(" | ")[0] for r in dele)
print("DEL 细分", dict(tag))

def show(rs, n, title):
    print("\n####", title, len(rs))
    for r in random.sample(rs, min(n, len(rs))):
        d = con.execute("SELECT qtype,stem,options,answer,analysis FROM questions WHERE id=?", (r["qid"],)).fetchone()
        if not d: continue
        print(f"  qid={r['qid']} {d[0]} [{r['reason'].split('|')[0].strip()}] ans={repr((d[3] or '')[:14])}")
        print(f"    题干: {(d[1] or '')[:66]!r}")
        print(f"    解析: {(d[4] or '')[:44]!r}")

show(rescue, 10, "RESCUE 抽样")
for t in ("DEL_FRAG", "DEL_NOANS", "DEL_NOANL"):
    show([r for r in dele if r["reason"].startswith(t)], 8, t)
con.close()
