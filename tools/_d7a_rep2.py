# -*- coding: utf-8 -*-
"""七上数学：最终可打印 Markdown 报告"""
import csv, sys, collections

F = sys.argv[1]
OUT = sys.argv[2]

rows = list(csv.DictReader(open(F, encoding="utf-8-sig")))
paper = [r for r in rows if r["kind"] == "paper"]
other = [r for r in rows if r["kind"] != "paper"]


def num(x):
    try:
        return float(x)
    except Exception:
        return None


def pm(r):
    pg, nq = num(r["npages"]), num(r["nq"])
    return "%.1f" % (nq / pg) if pg else "-"


cnt = collections.Counter(r["verdict"] for r in paper)
sc = collections.Counter(r["same"] for r in paper)
L = []
L.append("# 七上数学 · 重解析与入库判定报告（全程未写库）\n")
L.append("源目录 `D:\\资料库\\04 待归类\\新增初中数学试卷\\七上数学`｜文件 %d 份 = 试卷 **%d** / 答案卷 %d / 非试卷 %d"
         % (len(rows), len(paper), sum(1 for r in other if r["kind"] == "answer"),
            sum(1 for r in other if r["kind"] == "nonpaper")))
L.append("")
L.append("## 结论先行\n")
L.append("- **可入库 {} 卷**：序号严格 + 对照率 ≥60% + 待人工核 <30%。".format(cnt.get("可入库", 0)))
L.append("- **需确认 {} 卷**：主因是解析不足、序号不严格、与库内同卷有差异。".format(cnt.get("需确认", 0)))
L.append("- **不入库 {} 卷**：{}。".format(cnt.get("不入库", 0), "、".join("{} {}".format(v, k) for k, v in collections.Counter(r["why"].split("（")[0] for r in paper if r["verdict"] == "不入库").items())))
L.append("- **关键发现：库内同名 ≠ 同一份卷。** 136 卷里 123 卷库内有同名资源，逐题比对后只有 26 卷是同一份卷"
         "（差异多为库内旧卷欠切），**94 卷是同名异卷**——名字一样、题目内容完全不同，实为新增内容。"
         "若按“同名即重复”处理，这 94 卷会被整体误判丢弃。")
L.append("")
L.append("## 一、与库内同名卷的关系\n")
L.append("| 关系 | 卷数 | 含义 | 处置 |")
L.append("|---|---|---|---|")
L.append("| 同名异卷 | %d | 库内有同名资源但题目内容不同（题干相似度中位数 0.05–0.46） | 按新增卷，可入库 |" % sc.get("同名异卷", 0))
L.append("| 同卷差异 | %d | 确为同一份卷，差异多为库内旧卷切题不全 | 需确认，走“仅补库内没有的题” |" % sc.get("同卷差异", 0))
L.append("| 零差异 | %d | 库内已有且一致 | 不入库 |" % sc.get("零差异", 0))
L.append("| 库内无同名 | %d | 全新 | 可入库 |" % sc.get("库内无同名", 0))
L.append("")
L.append("> 入库提醒：94 卷同名异卷若直接入库，库内会出现两条同名资源。入库时须在资源名后追加来源标记（如 `（新增·七上）`）或写入 `dup_of` 备注，避免组卷时混淆。")
L.append("")
L.append("## 二、判定分布\n")
L.append("| 判定 | 卷数 | 占试卷 |")
L.append("|---|---|---|")
for k in ("可入库", "需确认", "不入库"):
    L.append("| {} | {} | {:.0f}% |".format(k, cnt.get(k, 0), cnt.get(k, 0) / max(1, len(paper)) * 100))
L.append("")
L.append("## 三、序号严格性\n")
ok = sum(1 for r in paper if r["strict"] == "ok")
L.append("strict 通过 **{}/{}（{:.0f}%）**；未通过 {} 卷：题号重复 {}、偏移不恒定 {}、无题 {}。".format(
    ok, len(paper), ok / max(1, len(paper)) * 100,
    len(paper) - ok,
    sum(1 for r in paper if "题号重复" in r["strict"]),
    sum(1 for r in paper if "偏移不恒定" in r["strict"]),
    sum(1 for r in paper if r["strict"] == "无题")))
L.append("")
L.append("题号重复的主因已定位并修掉两大类：①**原卷与解析版合体 PDF**——同一份 PDF 前半是题目、后半是带答案的重复题目，"
         "按题号把两套都切了进来；已加入「同题号 + 题干汉字序列相似度 ≥0.80 则合并、答案取解析版那条」的处理，"
         "strict 通过数由 37 升至 52。②专项训练册题号分组重编（每组从 1 开始），属无法切段的汇编，按规则不入库。")
L.append("")
L.append("## 四、可入库 %d 卷（可直接进入库闸门）\n" % cnt.get("可入库", 0))
L.append("| 卷名 | 页 | 新题 | 对照率 | 与库关系 |")
L.append("|---|---|---|---|---|")
for r in sorted([x for x in paper if x["verdict"] == "可入库"], key=lambda x: x["name"]):
    L.append("| %s | %s | %s | %s | %s |" % (r["name"][:46], r["npages"] or "-", r["nq"], r["cov"], r["same"]))
L.append("")
L.append("## 五、解析不足 %d 卷（须重解，不进入差异对比）\n" % sum(1 for r in paper if "解析不足" in r["why"]))
L.append("| 卷名 | 页数 | 新题数 | 库题数 | 页均 | 命中判据 |")
L.append("|---|---|---|---|---|---|")
for r in sorted([x for x in paper if "解析不足" in x["why"]], key=lambda x: -(num(x["npages"]) or 0)):
    L.append("| %s | %s | %s | %s | %s | %s |" % (r["name"][:42], r["npages"] or "-", r["nq"], r["nbank"], pm(r),
                                                r["why"].split("：", 1)[-1][:44]))
L.append("")
L.append("## 六、六类产物口径（每卷一行）\n")
L.append("| 字段 | 取值 |")
L.append("|---|---|")
L.append("| 卷型 | paper / answer / nonpaper |")
L.append("| 序号严格 | ok / ✗（题号重复·偏移不恒定·无题） |")
L.append("| 新题数 / 库题数 / 页数 / 页均 | 见下表 |")
L.append("| 答案来源 | 卷内答案段 / 配对答案文件 / 无 |")
L.append("| 回填候选 / 有效 / 回滚 | 本轮不写库，候选仅统计（cand 列），回填 0 / 回滚 0 |")
L.append("| 对照率 | 原卷文本层模糊匹配 cov≥0.60 的题占全部切题的比例 |")
L.append("| 差异条数 | 与库内同名卷逐题比对（题干/答案/选项/仅新/仅库）合计 |")
L.append("")
L.append("## 七、逐卷总表（%d 卷，按判定排序）\n" % len(paper))
L.append("| # | 卷名 | 页 | 新题 | 库题 | 页均 | 序号 | 对照率 | 待核 | 差异 | 与库关系 | 判定 | 结论 |")
L.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for i, r in enumerate(sorted(paper, key=lambda x: ({"可入库": 0, "需确认": 1, "不入库": 2}[x["verdict"]], x["name"])), 1):
    L.append("| %d | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
        i, r["name"][:44], r["npages"] or "-", r["nq"], r["nbank"], pm(r),
        "ok" if r["strict"] == "ok" else "✗", r["cov"], r["softn"], r["ndiff"], r["same"],
        r["verdict"], r["why"][:30]))
L.append("")
L.append("## 八、非试卷（不计入对照与入库）\n")
kinds = collections.Counter(r["kind"] for r in other)
L.append("答案卷 %d 份（作答案来源，本身不入库）、非试卷 %d 份（知识清单 / 考点梳理 / 讲义类，按 §65 排除）。"
         % (kinds.get("answer", 0), kinds.get("nonpaper", 0)))
L.append("")
L.append("## 九、下一步（入库闸门，与解析分开执行）\n")
L.append("1. 30 卷可入库：先过全库指纹查重 → 增量 INSERT → 同名异卷改名 → 图片搬 `data/media/<rid>/` → 核对缺图 0。")
L.append("2. 53 卷解析不足：调 PDF 分栏/公式处理重解后重新判，不得按当前结果入库。")
L.append("3. 26 卷同卷差异：只补库内没有的题，答案留空待补，禁止覆盖库内原答案。")
L.append("4. 全部动作先 dry run 打印清单，显式 `--apply` 才写库。")

open(OUT, "w", encoding="utf-8").write("\n".join(L))
print("->", OUT)
