# -*- coding: utf-8 -*-
"""102 条待删 dry：合并 fix39+del63，核现存/池别/分组，查 q_review_log 历史记录 code 分布。"""
import sqlite3, csv, os, glob, collections, datetime
ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export")
con = sqlite3.connect("file:%s/data/app.db?mode=ro" % ROOT, uri=True)

def load(pat):
    cs = [x for x in glob.glob(os.path.join(EXP, pat)) if not any(k in x for k in ("keep","final","bak"))]
    return list(csv.DictReader(open(sorted(cs)[-1], encoding="utf-8-sig")))

fix = load("outside_fix_20*.csv"); dele = load("outside_del_20*.csv")
rows = fix + dele
ids = []; grp = {}
for r in rows:
    if r["qid"] not in grp:
        ids.append(r["qid"]); grp[r["qid"]] = r["kind"]
print("fix", len(fix), "del", len(dele), "合并去重", len(ids))

alive, outside, inside, gone = 0, 0, 0, []
for q in ids:
    d = con.execute("SELECT pickable FROM questions WHERE id=?", (q,)).fetchone()
    if not d: gone.append(q); continue
    alive += 1
    if d[0] == 0: outside += 1
    else: inside += 1
print("现存", alive, "池外", outside, "在池异常", inside, "已不存在", len(gone))
if inside:
    for q in ids:
        d = con.execute("SELECT pickable FROM questions WHERE id=?", (q,)).fetchone()
        if d and d[0] != 0: print("  在池异常", q, grp[q])
print("分组", dict(collections.Counter(grp.values())))

# q_review_log 现有记录 code 分布
ph = ",".join("?" for _ in ids)
codes = collections.Counter()
for (c,) in con.execute(f"SELECT code FROM q_review_log WHERE qid IN ({ph})", ids):
    codes[c] += 1
print("待删题 q_review_log 现有记录:", dict(codes))
# purge/留痕类（code 以 D502/POOL/RES/OUTFIX 开头）需保留
KEEP = ("D502", "POOLDEL", "RES", "OUTFIX", "FIGFIX", "IMGFIX")
keep_n = sum(n for c, n in codes.items() if c.startswith(KEEP))
print("其中历史留痕/修复记录(保留):", keep_n)
con.close()
