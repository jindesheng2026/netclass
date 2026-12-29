# -*- coding: utf-8 -*-
"""数学归档：复制到 D:\资料库\01 教学资源\初中\{年级}\数学\{类别}\{版本|城市}\

  python tools/arch_math.py           # 预览
  python tools/arch_math.py --run     # 执行
"""
import os, re, sys, json, shutil, csv, collections

ROOT = r"E:\jin\netclass"
os.chdir(ROOT)
SRC = r"E:\BaiduNetdiskDownload\初中整理266"
DST = r"D:\资料库\01 教学资源\初中"
SCAN = os.path.join(ROOT, "data", "math_scan.jsonl")
LIST = os.path.join(ROOT, "data", "export", "数学归档清单.csv")

CITY_SUB = ("统考真题", "中考真题", "模拟卷")


def main():
    run = "--run" in sys.argv
    rows = [json.loads(l) for l in open(SCAN, encoding="utf-8")]
    seen, seen_size = set(), {}
    keep, drop = [], []
    stat = collections.Counter()
    for r in rows:
        rel, name = r["rel"], r["name"]
        if rel.lower() in seen:
            stat["重复路径"] += 1; drop.append((rel, "重复路径")); continue
        seen.add(rel.lower())
        try:
            sz = os.path.getsize(os.path.join(SRC, rel))
        except OSError:
            sz = 0
        sig = (name.lower(), sz)
        if sz and sig in seen_size:
            stat["重复内容"] += 1; drop.append((rel, "重复内容=同目录副本")); continue
        seen_size[sig] = rel

        cat = r["cat"]
        if cat == "答题卡":
            stat["答题卡(非试卷)"] += 1; drop.append((rel, "答题卡")); continue
        if r["gate"] != "ok":
            if not (r["gate"] == "noanswer" and cat in ("讲义", "教辅整书")):
                stat["质量门-" + r["gate"]] += 1; drop.append((rel, r.get("msg") or r["gate"])); continue

        ver = r["ver"] or "未标注版本"
        grade = r["grade"]
        if cat in CITY_SUB:
            sub = r["city"] or "未标注城市"
        elif r["term"] == "中考":
            sub = ""            # 中考专项复习是跨版本通用
        else:
            sub = ver
        dest = os.path.join(DST, grade, "数学", cat, sub) if sub else os.path.join(DST, grade, "数学", cat)
        keep.append((rel, name, grade, cat, ver, r["city"] or "", r["nq"], r["nans"], dest))
        stat[cat] += 1

    print("扫描 %d → 入库 %d，放弃 %d" % (len(rows), len(keep), len(drop)))
    print("\n类别：")
    for k, v in stat.most_common():
        print("  %-14s %d" % (k, v))
    print("\n版本（非真题类）：")
    for k, v in collections.Counter(x[3] for x in keep if x[3] not in CITY_SUB).most_common():
        print("  %-22s %d" % (k, v))
    print("\n城市（真题/模拟类）：")
    for k, v in collections.Counter(x[5] or "未标注城市" for x in keep if x[3] in CITY_SUB).most_common(15):
        print("  %-22s %d" % (k, v))
    print("\n目标目录 %d 个，前 20：" % len(set(x[8] for x in keep)))
    for d, v in collections.Counter(x[8] for x in keep).most_common(20):
        print("  %-70s %d" % (d.replace(DST, "D:\\资料库"), v))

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
        print("\n（预览，未复制。加 --run 执行）")
        return
    ok = err = 0
    for x in keep:
        src = os.path.join(SRC, x[0]); dest = x[8]
        os.makedirs(dest, exist_ok=True)
        t = os.path.join(dest, x[1])
        if os.path.exists(t):
            b, e = os.path.splitext(x[1]); t = os.path.join(dest, b + "_2" + e)
        try:
            shutil.copy2(src, t); ok += 1
        except Exception as ex:
            err += 1
            if err <= 5:
                print("  失败 %s: %s" % (x[0], ex))
    print("复制完成 %d，失败 %d" % (ok, err))


if __name__ == "__main__":
    main()
