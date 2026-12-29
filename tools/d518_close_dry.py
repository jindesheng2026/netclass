# -*- coding: utf-8 -*-
import sys, os, sqlite3, collections
ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT)
import qa

con = sqlite3.connect(r"file:" + os.path.join(ROOT, "data", "app.db") + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row

res = qa.close_gate(con, ledger=None, apply_=False)

print("dry run 复算：可出池 drop=%d  清过期 flag=%d" % (res["dropped"], res["cleared"]))
by_flag = collections.Counter(x[2] for x in res["drop"])
print("--- drop 按 flag ---")
for f, n in by_flag.most_common():
    print("  %-20s %d" % (f, n))

print("--- 抽样 ---")
seen = set()
for x in res["drop"]:
    f = x[2]
    if f in seen:
        continue
    seen.add(f)
    stem = x[5] if isinstance(x[5], str) else str(x[5])
    print("  #%d [%s] %s" % (x[0], f, stem.replace("\n", " ")[:60]))
con.close()
