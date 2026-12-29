# -*- coding: utf-8 -*-
"""七上数学：生成可打印 Markdown 汇总报告"""
import csv, sys, collections, os

F = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else r"E:\jin\netclass\data\export\D7A_七上数学_汇总报告.md"

rows = list(csv.DictReader(open(F, encoding="utf-8-sig")))
paper = [r for r in rows if r["kind"] == "paper"]
other = [r for r in rows if r["kind"] != "paper"]


def d_of(r):
    parts = r["path"].split("\\")
    return parts[-2] if len(parts) > 2 else "?"


def num(x):
    try:
        return float(x)
    except Exception:
        return None


L = []
L.append("# 七上数学目录 重解析结果（不写库 · 逐卷待决）\n")
L.append("源目录：`D:\\资料库\\04 待归类\\新增初中数学试卷\\七上数学`  ")
L.append("文件 %d 份：试卷 %d / 答案卷 %d / 非试卷 %d  \n" % (
    len(rows), len(paper), sum(1 for r in other if r["kind"] == "answer"), sum(1 for r in other if r["kind"] == "nonpaper")))

L.append("## 一、判定汇总\n")
cnt = collections.Counter(r["verdict"] for r in paper)
L.append("| 判定 | 卷数 | 占试卷 |")
L.append("|---|---|---|")
for k in ("可入库", "需确认", "不入库"):
    L.append("| %s | %d | %.0f%% |" % (k, cnt.get(k, 0), cnt.get(k, 0) / max(1, len(paper)) * 100))
L.append("")

L.append("## 二、序号严格性\n")
ok = sum(1 for r in paper if r["strict"] == "ok")
L.append("strict 通过 **%d/%d（%.0f%%）**\n" % (ok, len(paper), ok / max(1, len(paper)) * 100))
sc = collections.Counter()
for r in paper:
    s = r["strict"]
    key = "ok" if s == "ok" else s.split(" ")[0].split("[")[0].strip()
    sc[key] += 1
L.append("| 类型 | 卷数 |")
L.append("|---|---|")
for k, v in sc.most_common():
    L.append("| %s | %d |" % (k, v))
L.append("")

L.append("## 三、解析不足（%d 卷）\n" % sum(1 for r in paper if "解析不足" in r["why"]))
L.append("| 卷名 | 页数 | 新题数 | 库题数 | 页均 | 原因 |")
L.append("|---|---|---|---|---|---|")
for r in paper:
    if "解析不足" in r["why"]:
        pg, nq, nb = num(r["npages"]), num(r["nq"]), num(r["nbank"])
        pm = "%.1f" % (nq / pg) if pg else "-"
        L.append("| %s | %s | %s | %s | %s | %s |" % (r["name"][:40], r["npages"] or "-", r["nq"], r["nbank"], pm, r["why"].split("：", 1)[-1][:40]))
L.append("")

L.append("## 四、可入库候选（%d 卷）\n" % cnt.get("可入库", 0))
L.append("| 卷名 | 页 | 新题 | 对照率 | 序号 | 答案来源 |")
L.append("|---|---|---|---|---|---|")
for r in paper:
    if r["verdict"] == "可入库":
        L.append("| %s | %s | %s | %s | %s | %s |" % (r["name"][:44], r["npages"] or "-", r["nq"], r["cov"], r["strict"], r["note"] or "卷内"))
L.append("")

L.append("## 五、需确认 · 按原因分组\n")
grp = collections.Counter()
for r in paper:
    if r["verdict"] != "需确认":
        continue
    w = r["why"]
    key = "解析不足" if w.startswith("解析不足") else ("序号不严格" if "序号不严格" in w else ("与库有差异" if "与库有差异" in w else ("待人工核" if "待人工核" in w else w[:20])))
    grp[key] += 1
L.append("| 原因 | 卷数 |")
L.append("|---|---|")
for k, v in grp.most_common():
    L.append("| %s | %d |" % (k, v))
L.append("")

L.append("## 六、逐卷总表（%d 卷）\n" % len(paper))
L.append("| # | 卷名 | 页 | 新题 | 库题 | 页均 | 序号 | 对照率 | 待人工核 | 差异 | 答案来源 | 判定 | 结论 |")
L.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for i, r in enumerate(sorted(paper, key=lambda x: (x["verdict"], x["path"])), 1):
    pg, nq, nb = num(r["npages"]), num(r["nq"]), num(r["nbank"])
    pm = "%.1f" % (nq / pg) if pg else "-"
    L.append("| %d | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
        i, r["name"][:46], r["npages"] or "-", r["nq"], r["nbank"], pm,
        "ok" if r["strict"] == "ok" else "✗", r["cov"], r["softn"], r["ndiff"],
        (r["note"] or "卷内/无")[:18], r["verdict"], r["why"][:34]))
L.append("")

L.append("## 七、非试卷（不进对照、不入库）\n")
L.append("| 卷名 | 类型 |")
L.append("|---|---|")
for r in other:
    L.append("| %s | %s |" % (r["name"][:56], "答案卷" if r["kind"] == "answer" else "非试卷"))
L.append("")

open(OUT, "w", encoding="utf-8").write("\n".join(L))
print("->", OUT, len(L), "lines")
