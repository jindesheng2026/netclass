# -*- coding: utf-8 -*-
import csv, sys, collections

f = sys.argv[1] if len(sys.argv) > 1 else r"data\export\D7A_七上数学_20261209_144530.csv"
rows = list(csv.DictReader(open(f, encoding="utf-8-sig")))
print("total rows", len(rows))

paper = [r for r in rows if r["kind"] == "paper"]
print("paper", len(paper))
print("\n== verdict ==")
for k, v in collections.Counter(r["verdict"] for r in paper).most_common():
    print(f"  {k:8s} {v}")
print("\n== strict ==")
for k, v in collections.Counter(r["strict"] for r in paper).most_common():
    print(f"  {k:34s} {v}")

ok = [r for r in paper if r["verdict"] == "可入库"]
print("\n== 可入库 %d ==" % len(ok))
for r in ok:
    print("  %-58s nq=%-4s nbank=%-4s cov=%-5s %s" % (r["name"][:56], r["nq"], r["nbank"], r["cov"], r["strict"]))
