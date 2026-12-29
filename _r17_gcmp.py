import csv, glob, os
fs = sorted(glob.glob(r"data\export\golden_fail_*.csv"), key=os.path.getmtime)
def qids(f): return [r["qid"] for r in csv.DictReader(open(f, encoding="utf-8-sig"))]
a, b = qids(fs[-2]), qids(fs[-1])
print("上一批", len(a), "本批", len(b))
print("新增:", sorted(set(b)-set(a)))
print("消失:", sorted(set(a)-set(b)))
