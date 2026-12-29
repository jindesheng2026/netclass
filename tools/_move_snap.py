# -*- coding: utf-8 -*-
"""move 前：把 30 个目标目录的现存文件全量快照存 CSV"""
import csv, json, os, datetime, time
ROOT = r"D:\资料库\01 教学资源"
plan = json.load(open(r"E:\jin\netclass\data\_move_plan.json", encoding="utf-8"))
dirs = sorted({p["dst_dir"] for p in plan})
ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
out = r"E:\jin\netclass\data\export\归档修正_目标目录快照_%s.csv" % ts
n = 0
t0 = time.time()
with open(out, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["目标目录", "相对路径", "文件名", "字节", "修改时间"])
    for d in dirs:
        if not os.path.isdir(d):
            w.writerow([d.replace(ROOT, "."), "", "<<目录不存在>>", 0, ""])
            continue
        for base, sub, fs in os.walk(d):
            for fn in fs:
                fp = os.path.join(base, fn)
                try:
                    st = os.stat(fp)
                except OSError:
                    continue
                w.writerow([d.replace(ROOT, "."), os.path.relpath(fp, d).replace(os.sep, "/"),
                            fn, st.st_size, datetime.datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M")])
                n += 1
print("快照 %d 文件 / %d 目录 / %.1fs → %s" % (n, len(dirs), time.time() - t0, out))
