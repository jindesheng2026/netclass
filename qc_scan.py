# -*- coding: utf-8 -*-
"""qc_scan.py —— 全库统一质检扫描（只读，不改库）

用法：
  python qc_scan.py --limit 20000        # 抽样前 2 万题，验证误报率
  python qc_scan.py --all                # 全库 pickable=1
  python qc_scan.py --all --from-id 2259600
输出：
  data/export/qc_scan_<tag>.json   每族命中数 + 抽样
  data/export/qc_scan_<tag>.csv    明细（code,id,rid,seq,字段,片段）
"""
import sys, os, re, json, csv, argparse, time, collections
sys.path.insert(0, r"E:\jin\netclass")
import db, qc_rules

MEDIA = r"E:\jin\netclass\data\media"

ap = argparse.ArgumentParser()
ap.add_argument("--limit", type=int, default=0)
ap.add_argument("--all", action="store_true")
ap.add_argument("--from-id", type=int, default=0)
ap.add_argument("--tag", default="all")
ap.add_argument("--sample", type=int, default=6, help="每族抽样条数")
A = ap.parse_args()

OUT = r"E:\jin\netclass\data\export"

# ---------------- 卷级聚合（重复 stem / 答案塌缩）
print("[1/3] 卷级聚合 …")
dups = {}
t0 = time.time()
with db.db() as conn:
    conn.execute("PRAGMA busy_timeout=900000")
    for rid, stem, opts, ans, n in conn.execute(
            "select resource_id, stem, options, coalesce(answer,''), count(*) n from questions "
            "where pickable=1 group by resource_id, stem, options, coalesce(answer,'') having count(*)>1"):
        dups[(rid, stem)] = n
    collapses = {}
    for rid, ans, n in conn.execute(
            "select resource_id, answer, count(*) n from questions "
            "where pickable=1 and length(answer)>3 group by resource_id, answer having count(*)>2"):
        collapses[(rid, ans)] = n
print("   重复 stem 组 %d，答案塌缩组 %d，用时 %.1fs" % (len(dups), len(collapses), time.time() - t0))

# ---------------- 媒体清单缓存
filenames_cache = {}

def img_state(rid, fn):
    d = filenames_cache.get(rid)
    if d is None:
        p = os.path.join(MEDIA, str(rid))
        d = set(os.listdir(p)) if os.path.isdir(p) else set()
        filenames_cache[rid] = d
    if fn not in d:
        return "missing", None
    try:
        from PIL import Image
        fp = os.path.join(MEDIA, str(rid), fn)
        w, h = Image.open(fp).size
        if w <= 8 and h <= 8:
            return "tiny", (w, h)
        if w > 2400 or h > 1800:
            return "big", (w, h)
    except Exception:
        pass
    return "ok", None

# ---------------- 主扫描
print("[2/3] 逐题扫描 …")
stat = collections.Counter()
samples = collections.defaultdict(list)
rows_csv = []
cnt = 0
last_id = A.from_id
t0 = time.time()

SQL = ("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,"
       "r.name vname from questions q join resources r on r.id=q.resource_id "
       "where q.pickable=1 and q.id>? order by q.id limit ?")

with db.db() as conn:
    conn.execute("PRAGMA busy_timeout=900000")
    while True:
        rows = conn.execute(SQL, (last_id, 5000)).fetchall()
        if not rows:
            break
        for r in rows:
            last_id = r["id"]
            cnt += 1
            rid = r["resource_id"]
            ctx = {"vname": re.sub(r"\.(pdf|docx|doc)$", "", r["vname"] or "", flags=re.I)}
            # 卷级
            if (rid, r["stem"]) in dups:
                ctx["dup_stem"] = dups[(rid, r["stem"])]
            if (rid, r["answer"]) in collapses:
                ctx["ans_collapse"] = r["answer"]
            # 媒体
            imgs = qc_rules.IMG_RE.findall(r["stem"] or "")
            miss, small, big = [], [], []
            for fn in imgs[:6]:
                st, wh = img_state(rid, fn)
                if st == "missing":
                    miss.append(fn)
                elif st == "tiny":
                    small.append("%s %sx%s" % (fn, wh[0], wh[1]))
                elif st == "big":
                    big.append("%s %sx%s" % (fn, wh[0], wh[1]))
            if miss:
                ctx["img_missing"] = miss
            if small:
                ctx["img_tiny"] = small
            if big:
                ctx["img_big"] = big

            hits = qc_rules.judge_all(r, ctx)
            for code, name, group, sev, kind, det, src in hits:
                stat[code] += 1
                if len(samples[code]) < A.sample:
                    samples[code].append({"id": r["id"], "rid": rid, "seq": r["seq"],
                                          "stem": (r["stem"] or "")[:90].replace("\n", "⏎"),
                                          "det": det})
                rows_csv.append([code, name, r["id"], rid, r["seq"], r["qtype"],
                                 (r["stem"] or "")[:80].replace("\n", "⏎"),
                                 json.dumps(det, ensure_ascii=False)[:120]])
        if A.limit and cnt >= A.limit:
            break
        if A.all and cnt % 100000 < 5000 and cnt:
            print("   … %d 题，%.0fs" % (cnt, time.time() - t0))

print("[3/3] 汇总：扫 %d 题，用时 %.0fs" % (cnt, time.time() - t0))

# ---------------- 输出
p_json = os.path.join(OUT, "qc_scan_%s.json" % A.tag)
p_csv = os.path.join(OUT, "qc_scan_%s.csv" % A.tag)
json.dump({"scanned": cnt, "stat": dict(stat), "samples": dict(samples)},
          open(p_json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
with open(p_csv, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["code", "name", "qid", "rid", "seq", "qtype", "stem", "detail"])
    w.writerows(rows_csv)
print("写出", p_json)
print("写出", p_csv, len(rows_csv), "行")

print("\n# 命中统计")
tot = sum(stat.values())
for code, name, group, sev, kind, fn, src in qc_rules.RULES:
    print("%-4s %-5s %7d  %s" % (code, kind, stat.get(code, 0), name))
print("合计命中行", tot)


