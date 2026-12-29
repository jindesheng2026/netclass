# -*- coding: utf-8 -*-
"""汇总在池待删清单：DEL_SAFE3 + DEL_TIGHT12(剔留观察2156541) + FIX316 + IMG6 + 嵌答案76。
dry：复核现存性/在池状态，导出待删清单 CSV，不写库。
"""
import sqlite3, csv, os, glob, collections, datetime
ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export")
con = sqlite3.connect("file:%s/data/app.db?mode=ro" % ROOT, uri=True)

b = list(csv.DictReader(open(sorted(glob.glob(os.path.join(EXP, "pool_bucket_*.csv")))[-1], encoding="utf-8-sig")))
k = list(csv.DictReader(open(sorted(glob.glob(os.path.join(EXP, "pool_tightkeep_*.csv")))[-1], encoding="utf-8-sig")))

KEEP = {"2156541"}  # 留观察：有答案有解析，仅次问截断
sel = []  # (qid, rid, qtype, ha, bucket, flag, src)
for r in b:
    if r["qid"] in KEEP: continue
    if r["bucket"] in ("DEL_SAFE", "DEL_TIGHT"):
        sel.append((r["qid"], r["rid"], r["qtype"], r["has_answer"], r["bucket"], r["flag"], r["bucket"]))
    elif r["bucket"] == "FIX":
        sel.append((r["qid"], r["rid"], r["qtype"], r["has_answer"], "DEL_FIX", r["flag"], "FIX316"))
    elif r["bucket"] == "IMG":
        sel.append((r["qid"], r["rid"], r["qtype"], r["has_answer"], "DEL_IMG", r["flag"], "IMG6"))
for r in k:
    if r["tight"].startswith("has_ans嵌答案"):
        sel.append((r["qid"], r["rid"], r["qtype"], r["has_answer"], "DEL_EMBED", r["flag"], "嵌答案76"))

# 去重
seen, dedup = {}, []
for s in sel:
    if s[0] in seen: continue
    seen[s[0]] = 1; dedup.append(s)

print("汇总条目", len(sel), "去重", len(dedup))
stat = collections.Counter(s[6] for s in dedup)
print("分档:", dict(stat))

# 复核现存性 + 在池
alive, outside, dead = 0, [], []
for s in dedup:
    d = con.execute("SELECT pickable FROM questions WHERE id=?", (s[0],)).fetchone()
    if d is None: dead.append(s[0])
    elif d[0] == 1: alive += 1
    else: outside.append(s[0])
print("现存在池", alive, "| 现存池外", len(outside), "| 已删", len(dead))
if outside: print("  池外样例", outside[:10])
if dead: print("  已删样例", dead[:10])

stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
out = os.path.join(EXP, f"pool_del_list_{stamp}.csv")
with open(out, "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp)
    w.writerow(["qid", "rid", "qtype", "has_answer", "bucket", "flag", "src"])
    for s in dedup: w.writerow(s)
print("清单", out, len(dedup))
con.close()
