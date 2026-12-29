import os, sys, re, json, sqlite3, collections
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
for qid in (366240, 1587515, 1427778, 145442):
    q = c.execute("SELECT points, analysis FROM questions WHERE id=?", (qid,)).fetchone()
    print("--- #%s" % qid)
    print("  points:", q["points"])
    print("  解析:", (q["analysis"] or "").replace("\n"," / ")[:150])
print()
bak = json.load(open(r"data\backup\考点搬points_v2_20261208_121150.json", encoding="utf-8"))
empty = sum(1 for x in bak if not (c.execute("SELECT analysis FROM questions WHERE id=?", (x["id"],)).fetchone()["analysis"] or "").strip())
print("改动 %d 题；解析变空 %d 题" % (len(bak), empty))
# 残留孤立考点文本（删除后剩下的、以「；」结尾或被删一半的）抽查
resid = c.execute("SELECT COUNT(*) FROM questions WHERE analysis LIKE '%；四则复合%'").fetchone()[0]
r2 = c.execute("SELECT COUNT(*) FROM questions WHERE analysis LIKE '%二氧化碳的用途%；%'").fetchone()[0]
print("残留检查（样本）：", resid, r2)
print()
print("=== 全库 points 标签 Top 20 ===")
cnt = collections.Counter()
for r in c.execute("SELECT points FROM questions WHERE points<>'[]'"):
    try:
        for t in json.loads(r["points"]): cnt[t] += 1
    except Exception: pass
for t, n in cnt.most_common(20):
    print("   %5d  %s" % (n, t))
c.close()
