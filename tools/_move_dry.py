# -*- coding: utf-8 -*-
"""归档错 69 卷 move 前 dry run：源/目标存在性、重名、目标目录规模"""
import csv, os, json
ROOT = r"D:\资料库\01 教学资源"
SRC = r"E:\jin\netclass\data\export\归档错_清单.csv"
rows = list(csv.DictReader(open(SRC, encoding="utf-8-sig")))
plan, miss_src, conflict, skip_kind = [], [], [], []
for r in rows:
    old = r["现有路径"]
    sug = r["建议目录"].replace("/", "\\")
    if not os.path.exists(old):
        miss_src.append((r["卷id"], old)); continue
    rel = os.path.relpath(old, ROOT).replace("/", "\\")
    seg = rel.split("\\")
    # seg[0]=学段 seg[1]=年级 seg[2]=学科 seg[3:]=子层+文件名
    tail = seg[3:] if len(seg) > 3 else []
    new_rel = sug + ("\\" + "\\".join(tail) if tail else "\\" + seg[-1])
    dst = os.path.join(ROOT, new_rel)
    same = os.path.normcase(os.path.abspath(dst)) == os.path.normcase(os.path.abspath(old))
    if same:
        skip_kind.append((r["卷id"], r["卷名"], "目标=源（建议原地）", old)); continue
    if os.path.exists(dst):
        conflict.append((r["卷id"], r["卷名"], old, dst)); continue
    plan.append({"卷id": r["卷id"], "卷名": r["卷名"], "src": old, "dst": dst,
                 "dst_dir": os.path.dirname(dst), "create_dir": not os.path.isdir(os.path.dirname(dst))})
print("清单 %d 行" % len(rows))
print("  源文件缺失：%d" % len(miss_src))
print("  目标与源相同（原地不动）：%d" % len(skip_kind))
print("  目标已存在同名文件（跳过）：%d" % len(conflict))
print("  可移动：%d 卷 / %d 个目标目录（其中需新建目录 %d 个）"
      % (len(plan), len({p['dst_dir'] for p in plan}), sum(1 for p in plan if p["create_dir"])))
for x in skip_kind: print("   原地:", x[0], x[1][:40], "|", x[3])
for x in conflict: print("   重名:", x[0], x[1][:40])
for x in miss_src: print("   缺源:", x[0], x[1][:70])
d = {}
for p in plan:
    d.setdefault(p["dst_dir"], 0); d[p["dst_dir"]] += 1
print("\n目标目录（按卷数）：")
for k, v in sorted(d.items(), key=lambda kv: -kv[1]):
    n = 0
    for base, dirs, fs in os.walk(k) if os.path.isdir(k) else []:
        n += len(fs)
    print("  %-3d %s  [现存文件 %d]" % (v, k.replace(ROOT, "."), n))
json.dump(plan, open(r"E:\jin\netclass\data\_move_plan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\n计划已存 data\\_move_plan.json")
