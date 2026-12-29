# -*- coding: utf-8 -*-
"""物理归档：按 年级\物理\类别\版本(或城市)\ 复制到 D:\资料库\01 教学资源\初中

先 dry-run 看分布，再加 --run 真复制。
  python tools/arch_ph.py            # 预览
  python tools/arch_ph.py --run      # 执行
"""
import os, re, sys, json, shutil, csv, collections

ROOT = r"E:\jin\netclass"
os.chdir(ROOT)
SRC = r"E:\BaiduNetdiskDownload\初中整理266"
DST = r"D:\资料库\01 教学资源\初中"
SCAN = os.path.join(ROOT, "data", "ph_scan.jsonl")
LIST = os.path.join(ROOT, "data", "export", "物理归档清单.csv")

# 路径中的【XX】→ 标准版本名
VER_TAG = {
    "人教": "人教版", "北京": "北京版", "北师": "北师大版", "教科": "教科版",
    "沪科": "沪科版", "沪科54": "沪科版（五四制）", "沪粤": "沪粤版",
    "苏科": "苏科版", "鲁科54": "鲁科版（五四制）", "鲁教": "鲁教版", "浙教": "浙教版",
}
TAG_RE = re.compile(r"[【\[]([^】\]]{1,8})[】\]]")
NAME_VER = [
    ("沪粤版", r"沪粤|粤沪"), ("沪科版", r"沪科(?!54)"), ("沪科版（五四制）", r"沪科54"),
    ("苏科版", r"苏科"), ("北师大版", r"北师"), ("教科版", r"教科(?!研)"),
    ("北京版", r"北京版"), ("人教版", r"人教"), ("鲁科版（五四制）", r"鲁科54"),
]

# 类别（按优先级）
def category(name, rel):
    n = name
    if re.search(r"答题卡|答案卷|纯答案", n):
        return "答题卡"
    if re.search(r"必刷题|一遍过|五三|教材全解|整书|全册|同步练习册", n):
        return "教辅整书"
    if re.search(r"讲义|学案|教案|知识清单|知识梳理|知识点|思维导图|复习提纲|背记|背诵|默写|归纳|清单", n):
        return "讲义"
    if re.search(r"模拟|一模|二模|三模|联考|适应性|调研|质检|诊断", n):
        return "模拟卷"
    if re.search(r"中考|学业水平|会考|升学", n):
        return "中考真题"
    if re.search(r"期末|期中|统考", n):
        return "统考真题"
    if re.search(r"专题|专项|压轴|易错|微专题|题型", n):
        return "专项训练"
    if re.search(r"单元|章末|章节|测试卷|月考|阶段", n):
        return "单元测试"
    if re.search(r"分层练习|一课一练|课时|课后|同步|每日一练|周练|练习", n):
        return "同步练"
    if re.search(r"复习|总复习|一轮|二轮", n):
        return "专项训练"
    if re.search(r"专题|专项", rel):
        return "专项训练"
    return "统考真题"


def version(rel, name):
    m = TAG_RE.search(rel)
    if m and m.group(1) in VER_TAG:
        return VER_TAG[m.group(1)], "路径标签"
    for k, pat in NAME_VER:
        if re.search(pat, name):
            return k, "文件名"
    m = TAG_RE.search(name)
    if m and m.group(1) in VER_TAG:
        return VER_TAG[m.group(1)], "文件名标签"
    return "未标注版本", ""


def city_of(r):
    c = r.get("city") or ""
    if c:
        return c
    return "未标注城市"


def main():
    run = "--run" in sys.argv
    rows = [json.loads(l) for l in open(SCAN, encoding="utf-8")]
    seen = set()
    seen_size = {}
    keep, drop = [], []
    stat = collections.Counter()
    for r in rows:
        rel, name = r["rel"], r["name"]
        key = rel.lower()
        if key in seen:
            stat["重复文件"] += 1; drop.append((rel, "重复文件")); continue
        seen.add(key)
        try:
            sz = os.path.getsize(os.path.join(SRC, rel))
        except OSError:
            sz = 0
        sig = (name.lower(), sz)
        if sz and sig in seen_size:
            stat["重复内容"] += 1; drop.append((rel, "重复内容=同目录副本")); continue
        seen_size[sig] = rel
        cat = category(name, rel)
        if cat == "答题卡":
            stat["答题卡(非试卷)"] += 1; drop.append((rel, "答题卡")); continue
        g = r["gate"]
        if g != "ok":
            # 讲义/教辅整书本身可以没有答案（如知识清单、思维导图），不算质量问题
            if not (g == "noanswer" and cat in ("讲义", "教辅整书")):
                stat["质量门-" + g] += 1
                drop.append((rel, (r.get("msg") or g)))
                continue
        ver, vsrc = version(rel, name)
        grade = r["grade"]
        is_exam = r.get("term") == "中考"
        if cat in ("统考真题", "中考真题", "模拟卷"):
            sub = city_of(r)
        elif is_exam:
            sub = ""          # 中考专题复习是跨版本通用资料，不再分版本层
        else:
            sub = ver
        dest = os.path.join(DST, grade, "物理", cat, sub) if sub else os.path.join(DST, grade, "物理", cat)
        keep.append((r["rel"], r["name"], grade, cat, ver, r["city"] or "", r["nq"], r["nans"], dest))
        stat[cat] += 1

    print("扫描 %d 份 → 入库 %d，放弃 %d" % (len(rows), len(keep), len(drop)))
    print("\n类别分布：")
    for k, v in stat.most_common():
        print("  %-12s %d" % (k, v))
    print("\n版本分布（入库）：")
    for k, v in collections.Counter(x[3] for x in keep if x[3] not in ("统考真题", "中考真题", "模拟卷")).most_common():
        print("  %-20s %d" % ("(类别)" + k, v))
    print("\n目标目录（前 40 个，按文件数）：")
    for d, v in collections.Counter(x[8] for x in keep).most_common(40):
        print("  %-72s %d" % (d.replace(DST, "D:\\资料库"), v))
    print("\n总目标目录数 %d" % len(set(x[8] for x in keep)))

    os.makedirs(os.path.dirname(LIST), exist_ok=True)
    with open(LIST, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["源文件", "文件名", "年级", "类别", "版本", "城市", "题数", "答案数", "归档目录", "状态"])
        for x in keep:
            w.writerow([x[0], x[1], x[2], x[3], x[4], x[5], x[6], x[7], x[8], "已归档" if run else "待归档"])
        for x in drop:
            w.writerow([x[0], os.path.basename(x[0]), "", "", "", "", "", "", "", "放弃:" + x[1]])
    print("\n清单 → %s" % LIST)

    if not run:
        print("\n（预览模式，未复制。加 --run 执行）")
        return
    ok = err = 0
    for x in keep:
        src = os.path.join(SRC, x[0]); dest = x[8]
        os.makedirs(dest, exist_ok=True)
        t = os.path.join(dest, x[1])
        if os.path.exists(t):
            base, ext = os.path.splitext(x[1])
            t = os.path.join(dest, base + "_2" + ext)
        try:
            shutil.copy2(src, t); ok += 1
        except Exception as e:
            err += 1
            if err <= 5:
                print("  失败 %s: %s" % (x[0], e))
    print("复制完成 %d 份，失败 %d" % (ok, err))


if __name__ == "__main__":
    main()
