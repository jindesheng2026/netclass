import os, sys, re, sqlite3
from collections import Counter, defaultdict
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
rows = c.execute("SELECT q.id, q.resource_id, q.analysis, q.pickable, r.subject FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.analysis IS NOT NULL AND length(trim(q.analysis))>0").fetchall()
TAGS = re.compile(r"【\s*(分析|解答|详解|点睛|点评|考点|解析)\s*】")
C = []
for r in rows:
    a = r["analysis"]
    if TAGS.search(a):
        continue
    C.append(r)
print("C 类（解析无【分析】【解答】【详解】等标签）：%d 题 / %d 卷，在池 %d" % (len(C), len(set(x["resource_id"] for x in C)), sum(1 for x in C if x["pickable"] == 1)))
print()
by = defaultdict(list)
for r in C:
    by[r["subject"] or "?"].append(r)
print("%-6s %6s %6s %8s %8s %8s" % ("学科", "题数", "卷数", "中位长", "平均长", "在池"))
for s, lst in sorted(by.items(), key=lambda x: -len(x[1])):
    ln = sorted(len((x["analysis"] or "").strip()) for x in lst)
    mid = ln[len(ln)//2]
    print("%-6s %6d %6d %8d %8.0f %8d" % (s, len(lst), len(set(x["resource_id"] for x in lst)), mid, sum(ln)/len(ln), sum(1 for x in lst if x["pickable"] == 1)))
print()
print("=== 各学科样例（解析前 90 字） ===")
for s, lst in sorted(by.items(), key=lambda x: -len(x[1])):
    print("---- %s ----" % s)
    for r in lst[:4]:
        print("  #%s 卷%s 池%d | %s" % (r["id"], r["resource_id"], r["pickable"], (r["analysis"] or "").replace("\n", " ")[:90]))
