# -*- coding: utf-8 -*-
"""补全被 70 字截断的答案（62 条）：按题目 id 从明细 raw 取全量答案，先搬图再改库"""
import os, sys, csv, re, json, time, sqlite3, shutil
os.chdir(r"E:\jin\netclass")
IMG = re.compile(r"【IMG:([^】]+)】")
ALT = (".png", ".jpg", ".jpeg", ".wmf", ".emf")
WRITE = "--write" in sys.argv

full = {}
for r in csv.DictReader(open(r"data\export\答案反查_明细_raw.csv", encoding="utf-8-sig")):
    full[int(r["题目id"])] = ((r["答案卷给出的答案"] or "").strip().replace("\n", " "),
                             int(r["答案卷rid"]))
conn = sqlite3.connect(r"data/app.db")
cur = conn.cursor()
fix = list(csv.DictReader(open(r"data\_ansov_fix.csv", encoding="utf-8-sig")))

bak, plan, skip = [], [], []
for x in fix:
    qid = int(x["题目id"])
    new, ans = full.get(qid, ("", 0))
    if not new:
        skip.append([qid, "raw无此条"])
        continue
    old = cur.execute("SELECT answer FROM questions WHERE id=?", (qid,)).fetchone()[0] or ""
    std = int(cur.execute("SELECT resource_id FROM questions WHERE id=?", (qid,)).fetchone()[0])
    dstd, dans = os.path.join("data/media", str(std)), os.path.join("data/media", str(ans))
    for fn in IMG.findall(new):
        root = os.path.splitext(fn)[0]
        if any(os.path.exists(os.path.join(dstd, root + e)) for e in ALT):
            continue
        for e in ALT:
            p = os.path.join(dans, root + e)
            if os.path.exists(p) and WRITE:
                os.makedirs(dstd, exist_ok=True)
                q = os.path.join(dstd, root + e)
                if not os.path.exists(q):
                    shutil.copy2(p, q)
    plan.append([qid, std, ans, old, new])
    bak.append(dict(qid=qid, old=old, new=new))

print("待补", len(plan), "| 弃", len(skip))
with open(r"data\backup\答案覆盖_截断补全_%s.json" % time.strftime("%Y%m%d_%H%M%S"),
          "w", encoding="utf-8") as f:
    json.dump(bak, f, ensure_ascii=False, indent=1)
if WRITE and plan:
    conn.execute("BEGIN")
    for qid, _, _, old, new in plan:
        cur.execute("UPDATE questions SET answer=? WHERE id=? AND answer=?", (new, qid, old))
    conn.commit()
ok = 0
for qid, _, _, _, new in plan:
    a = cur.execute("SELECT answer FROM questions WHERE id=?", (qid,)).fetchone()[0] or ""
    if a.strip() == new:
        ok += 1
print("落库复核 %d / %d" % (ok, len(plan)))
