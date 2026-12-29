import os, sys, re, json, sqlite3, random
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
bak = json.load(open(r"data\backup\考点搬points_20261208_120416.json", encoding="utf-8"))
print("改动题数:", len(bak))
empty = 0
for x in bak:
    q = c.execute("SELECT analysis FROM questions WHERE id=?", (x["id"],)).fetchone()
    if not (q["analysis"] or "").strip():
        empty += 1
print("解析被删空的题:", empty)
print()
random.seed(3)
for x in random.sample(bak, 4):
    q = c.execute("SELECT points, analysis FROM questions WHERE id=?", (x["id"],)).fetchone()
    print("--- #%s" % x["id"])
    print("  points 旧:", x["points"])
    print("  points 新:", q["points"])
    print("  解析旧:", (x["analysis"] or "").replace("\n"," / ")[:120])
    print("  解析新:", (q["analysis"] or "").replace("\n"," / ")[:120])
print()
# 组卷按 points LIKE 能不能命中
r = c.execute("SELECT COUNT(*) n FROM questions WHERE points LIKE '%欧姆定律的应用%' AND pickable=1").fetchone()
print("points LIKE 欧姆定律的应用 且在池:", r["n"])
c.close()
