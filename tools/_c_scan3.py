import os, sys, re, sqlite3
from collections import defaultdict
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
rows = c.execute("SELECT q.id, q.resource_id, q.analysis, q.pickable, r.subject FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.analysis IS NOT NULL AND length(trim(q.analysis))>0").fetchall()
SOLVE = re.compile(r"解\s*[:：]|故\s*选|故答案|答案\s*[:：]|答\s*[:：]|故填")
C = []
for r in rows:
    a = re.sub(r"[\s　]", "", r["analysis"])
    if SOLVE.search(a):
        continue
    if len(a) <= 60:
        C.append(r)
print("窄口径（无解题字样 + 去空白 ≤60 字）：%d 题 / %d 卷，在池 %d" % (
    len(C), len(set(x["resource_id"] for x in C)), sum(1 for x in C if x["pickable"] == 1)))
by = defaultdict(list)
for r in C:
    by[r["subject"] or "?"].append(r)
for s, lst in sorted(by.items(), key=lambda x: -len(x[1])):
    print("%-6s %6d 题 %5d 卷 | 中位 %d 字 | 在池 %d" % (s, len(lst), len(set(x["resource_id"] for x in lst)),
        sorted(len(re.sub(r"[\s　]", "", x["analysis"])) for x in lst)[len(lst)//2], sum(1 for x in lst if x["pickable"] == 1)))
print()
print("各学科抽 5 条，看是不是真的只有点评：")
import random
random.seed(7)
for s, lst in sorted(by.items(), key=lambda x: -len(x[1])):
    print("---- %s (%d) ----" % (s, len(lst)))
    for r in random.sample(lst, min(5, len(lst))):
        print("  #%s 卷%s | %s" % (r["id"], r["resource_id"], (r["analysis"] or "").replace("\n", " ")[:70]))
