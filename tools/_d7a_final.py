# -*- coding: utf-8 -*-
"""最终判定 v2：同名异卷不适用「新题<库题80%」判据（库卷是另一份卷，不是分母）"""
import csv, collections, statistics, time

M = r"data\export\D7A_七上数学_20261209_150213.csv"
D = r"data\export\D7A_差异明细_20261209_150213.csv"


def iv(r, k):
    try:
        return int(float(r[k] or 0))
    except Exception:
        return 0


def nq_f(r, k):
    try:
        return float(str(r[k] or "0").rstrip("%"))
    except Exception:
        return 0.0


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

for r in paper:
    for k in ("npages", "nq", "nans", "cand", "softn", "nbank", "ndiff"):
        r[k] = iv(r, k)
    r["covv"] = nq_f(r, "cov")
    r["nbank"] = iv(r, "nbank")
    if r["nbank"] == 0:
        r["same"] = "库内无同名"
    elif r["ndiff"] == 0:
        r["same"] = "零差异"
    else:
        r["same"] = same[r["name"]]

    why_orig = r["why"]
    # 解析不足判据逐条评估（第 4 条分母只在同卷/零差异时有效）
    parts = []
    if "页≥10 但题<8" in why_orig:
        parts.append("页≥10 但题<8")
    if "页均<1.0" in why_orig:
        parts.append("页均<1.0")
    if "绝对匹配<8" in why_orig:
        parts.append("绝对匹配<8")
    if "新题<80%库题" in why_orig and r["same"] in ("同卷差异", "零差异"):
        parts.append("新题<80%%库题(%d/%d)" % (r["nq"], r["nbank"]))
    dropped_lib = "新题<80%库题" in why_orig and r["same"] == "同名异卷"

    st_ok = r["strict"] == "ok"
    hit_ok = r["covv"] >= 60
    soft_ok = r["nq"] > 0 and r["softn"] / r["nq"] <= 0.30

    if r["msg"] and "文本过少" in r["msg"] or r["nq"] == 0:
        r["verdict"], r["why"] = "不入库", "无题（扫描版/解析失败）"
    elif parts:
        r["verdict"], r["why"] = "需确认", "解析不足：" + "；".join(parts)
    elif not st_ok:
        r["verdict"], r["why"] = "需确认", "序号不严格：" + r["strict"]
    elif not hit_ok:
        r["verdict"], r["why"] = "不入库", "对照率 %.0f%%" % r["covv"]
    elif not soft_ok:
        r["verdict"], r["why"] = "需确认", "待人工核 %.0f%%" % (r["softn"] / r["nq"] * 100)
    elif r["same"] == "零差异":
        r["verdict"], r["why"] = "不入库", "库内已有同名卷且零差异"
    elif r["same"] == "同卷差异":
        r["verdict"], r["why"] = "需确认", "同一卷与库有差异 %d 条（多为库内旧卷欠切）" % r["ndiff"]
    else:
        r["verdict"], r["why"] = "可入库", (
            "库内无同名" if r["same"] == "库内无同名" else "同名异卷（内容不同），按新增卷") + (
            "；已剔除误用的库题分母" if dropped_lib else "")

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
for k, v in collections.Counter(r["verdict"] for r in paper).most_common():
    print("  %-6s %d" % (k, v))
print("same:", dict(collections.Counter(r["same"] for r in paper)))
print("\n可入库 %d:" % sum(1 for r in paper if r["verdict"] == "可入库"))
for r in paper:
    if r["verdict"] == "可入库":
        print("  %-46s nq=%-3d ans=%-3d cov=%-4.0f%% %s" % (r["name"][:44], r["nq"], r["nans"], r["covv"], r["same"]))
