# -*- coding: utf-8 -*-
"""用重跑的全文明细（不再截 100 字）把 229 条覆盖写入的答案补成答案卷原文
只认「库里现值是原文前缀」的关系，绝不换一套答案。
用法：python tools\_ansov_refull2.py [--write]
"""
import os, sys, csv, re, json, time, sqlite3, shutil
os.chdir(r"E:\jin\netclass")
IMG = re.compile(r"【IMG:([^】]+)】")
ALT = (".png", ".jpg", ".jpeg", ".wmf", ".emf")
WRITE = "--write" in sys.argv

full = {}
for r in csv.DictReader(open(r"data\export\答案反查_明细_raw.csv", encoding="utf-8-sig")):
    full[int(r["题目id"])] = ((r["答案卷给出的答案"] or "").strip().replace("\n", " "),
                             int(r["答案卷rid"]))
conn = sqlite3.connect(r"data/app.db", timeout=60)
fix = list(csv.DictReader(open(r"data\export\答案覆盖_残缺修正明细.csv", encoding="utf-8-sig")))

plan, miss = [], []
for x in fix:
    qid = int(x["题目id"])
    f, ans = full.get(qid, ("", 0))
    cur = (conn.execute("SELECT answer FROM questions WHERE id=?", (qid,)).fetchone()[0] or "").strip()
    if not f:
        miss.append([qid, "明细无此条"])
        continue
    if cur == f:
        continue
    if not f.startswith(cur):
        miss.append([qid, "现值为原文前缀不成立"])
        continue
    std = conn.execute("SELECT resource_id FROM questions WHERE id=?", (qid,)).fetchone()[0]
    plan.append([qid, std, ans, cur, f])

print("待补 %d | 不处理 %d" % (len(plan), len(miss)), flush=True)
for m in miss[:10]:
    print("  ", m)

if WRITE and plan:
    with open(r"data\backup\答案覆盖_全文补正_%s.json" % time.strftime("%Y%m%d_%H%M%S"),
              "w", encoding="utf-8") as fh:
        json.dump([{"qid": p[0], "old": p[3], "new": p[4]} for p in plan], fh, ensure_ascii=False)
    for qid, std, ans, cur, new in plan:
        dstd, dans = os.path.join("data/media", str(std)), os.path.join("data/media", str(ans))
        for fn in IMG.findall(new):
            root = os.path.splitext(fn)[0]
            if any(os.path.exists(os.path.join(dstd, root + e)) for e in ALT):
                continue
            for e in ALT:
                p = os.path.join(dans, root + e)
                if os.path.exists(p):
                    os.makedirs(dstd, exist_ok=True)
                    q = os.path.join(dstd, root + e)
                    if not os.path.exists(q):
                        shutil.copy2(p, q)
    conn.execute("BEGIN")
    for qid, _, _, cur, new in plan:
        conn.execute("UPDATE questions SET answer=? WHERE id=? AND answer=?", (new, qid, cur))
    conn.commit()

ok = sum(1 for qid, _, _, _, new in plan
         if ((conn.execute("SELECT answer FROM questions WHERE id=?", (qid,)).fetchone()[0] or "").strip() == new))
print("落库复核 %d / %d" % (ok, len(plan)))
with open(r"data\_ansov_refull2.csv", "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["题目id", "试卷rid", "答案卷rid", "原", "全文"])
    w.writerows(plan)
