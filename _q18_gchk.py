import csv, glob, os
f = sorted(glob.glob(r"data\export\golden_fail_*.csv"), key=os.path.getmtime)[-1]
rows = list(csv.DictReader(open(f, encoding="utf-8-sig")))
print("文件", os.path.basename(f), "失败", len(rows))
qids = [r["qid"] for r in rows]
print("含1895507:", "1895507" in qids)
for r in rows[:25]:
    print(r["qid"], r["rid"], r["field"], r["why"])
