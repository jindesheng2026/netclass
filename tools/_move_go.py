# -*- coding: utf-8 -*-
"""执行 69 卷归档修正 move（排除早前列为「小升初、原地不动」的 2 卷）"""
import csv, json, os, shutil, datetime
ROOT = r"D:\资料库\01 教学资源"
SKIP = {"9379", "21231"}
plan = json.load(open(r"E:\jin\netclass\data\_move_plan.json", encoding="utf-8"))
plan = [p for p in plan if str(p["卷id"]) not in SKIP]
print("待移动 %d 卷" % len(plan))

ok, dup, fail, made = [], [], [], []
for p in plan:
    src, dst = p["src"], p["dst"]
    if not os.path.exists(src):
        fail.append((p, "源已不存在")); continue
    d = os.path.dirname(dst)
    if not os.path.isdir(d):
        os.makedirs(d, exist_ok=True); made.append(d)
    if os.path.exists(dst):
        dup.append((p, "目标已存在同名")); continue
    try:
        shutil.move(src, dst)
        ok.append(p)
    except Exception as e:
        fail.append((p, repr(e)))

ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
res = r"E:\jin\netclass\data\export\归档修正_move结果_%s.csv" % ts
with open(res, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["卷id", "卷名", "状态", "源路径", "目标路径"])
    for p in ok:     w.writerow([p["卷id"], p["卷名"], "已移动", p["src"], p["dst"]])
    for p, r in dup: w.writerow([p["卷id"], p["卷名"], "跳过-重名", p["src"], p["dst"]])
    for p, r in fail: w.writerow([p["卷id"], p["卷名"], "失败:" + r, p["src"], p["dst"]])
print("成功 %d / 重名跳过 %d / 失败 %d / 新建目录 %d" % (len(ok), len(dup), len(fail), len(made)))
for p, r in dup: print("  重名:", p["卷id"], p["卷名"][:40])
for p, r in fail: print("  失败:", p["卷id"], p["卷名"][:40], r[:80])
left = [p for p in plan if os.path.exists(p["src"])]
print("源仍存在（未动）%d" % len(left))
print("结果 CSV →", res)
json.dump([p for p in ok], open(r"E:\jin\netclass\data\_move_done.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
