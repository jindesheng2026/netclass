# -*- coding: utf-8 -*-
"""最终判定：区分「同名异卷（实为新增）」与「同卷差异」，重算三档并出报告数据"""
import csv, collections, statistics, os, time

M = r"data\export\D7A_七上数学_20261209_150213.csv"
D = r"data\export\D7A_差异明细_20261209_150213.csv"

detail = list(csv.DictReader(open(D, encoding="utf-8-sig")))
by = collections.defaultdict(list)
for r in detail:
    by[r["卷名"]].append(r)

same = {}
for name, rs in by.items():
    sims = [float(r["题干相似度"]) for r in rs if r["题干相似度"]]
    nstem = sum(1 for r in rs if r["差异类型"] == "题干不同")
    med = statistics.median(sims) if sims else None
    same[name] = "同名异卷" if (nstem and med is not None and med < 0.50) else "同卷差异"

rows = list(csv.DictReader(open(M, encoding="utf-8-sig")))
paper = [r for r in rows if r["kind"] == "paper"]
def iv(r, k):
    try:
        return int(float(r[k] or 0))
    except Exception:
        return 0


for r in paper:
    r["nbank"] = iv(r, "nbank")
    r["ndiff"] = iv(r, "ndiff")
    r["nq"] = iv(r, "nq")
    r["softn"] = iv(r, "softn")
    r["same"] = same.get(r["name"], "库内无同名" if r["nbank"] == 0 else "零差异")
    if r["nbank"] == 0:
        r["same"] = "库内无同名"

out = []
for r in paper:
    w = r["why"]
    if r["verdict"] == "不入库":
        out.append(r)
        continue
    if "解析不足" in w or "序号不严格" in w:
        out.append(r)
        continue
    if r["verdict"] == "可入库":
        out.append(r)
        continue
    # 走到「与库有差异」或「已有零差异」
    st_ok = r["strict"] == "ok"
    cov = float((r["cov"] or "0%").rstrip("%"))
    soft = int(r["softn"] or 0)
    nq = int(r["nq"] or 0)
    if not (st_ok and cov >= 60 and (nq == 0 or soft / nq <= 0.30)):
        r["verdict"], r["why"] = "不入库", "对照或待人工核不达标"
        out.append(r)
        continue
    if r["same"] == "同名异卷":
        r["verdict"], r["why"] = "可入库", "同名异卷（内容与原库卷不同），按新增卷入库"
    elif r["same"] == "同卷差异":
        r["verdict"], r["why"] = "需确认", "同一卷与库有差异 %s 条（多数为库内旧卷欠切）" % r["ndiff"]
    else:
        r["verdict"], r["why"] = "不入库", "库内已有同名卷且零差异"
    out.append(r)

ts = time.strftime("%Y%m%d_%H%M%S")
F2 = r"data\export\D7A_最终判定_%s.csv" % ts
keys = ["name", "kind", "npages", "nq", "nans", "cand", "strict", "cov", "softn", "nbank",
        "ndiff", "same", "verdict", "why", "note", "msg", "path"]
with open(F2, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
    w.writeheader()
    for r in paper + [x for x in rows if x["kind"] != "paper"]:
        w.writerow(r)

print("->", F2)
print("\n== 判定 ==")
for k, v in collections.Counter(r["verdict"] for r in paper).most_common():
    print("  %-6s %d" % (k, v))
print("\n== 与库关系 ==")
for k, v in collections.Counter(r["same"] for r in paper).most_common():
    print("  %-10s %d" % (k, v))
print("\n== 可入库 %d ==" % sum(1 for r in paper if r["verdict"] == "可入库"))
for r in paper:
    if r["verdict"] == "可入库":
        print("  %-50s nq=%-3s cov=%-4s %s" % (r["name"][:48], r["nq"], r["cov"], r["same"]))
