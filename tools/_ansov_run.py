# -*- coding: utf-8 -*-
"""用答案卷版本覆盖库里残缺答案（229 条），先搬图后改库，改前备份
用法：python tools\_ansov_run.py [--write]
"""
import os, sys, csv, re, json, time, sqlite3, shutil
os.chdir(r"E:\jin\netclass")
IMG = re.compile(r"【IMG:([^】]+)】")
WRITE = "--write" in sys.argv
TS = time.strftime("%Y%m%d_%H%M%S")

src = list(csv.DictReader(open(r"data\export\答案覆盖_候选.csv", encoding="utf-8-sig")))
# 候选表只用于挑人，答案一律按题目 id 回明细取全文，避免二次截断
FULL = {int(r["题目id"]): (r["答案卷给出的答案"] or "").strip().replace("\n", " ")
        for r in csv.DictReader(open(r"data\export\答案反查_明细_raw.csv", encoding="utf-8-sig"))}
conn = sqlite3.connect(r"data/app.db")
conn.row_factory = sqlite3.Row
cur = conn.cursor()

bak, plan, skip = [], [], []
for r in src:
    qid, std, ans = int(r["题目id"]), int(r["试卷rid"]), int(r["答案卷rid"])
    old = cur.execute("SELECT answer FROM questions WHERE id=?", (qid,)).fetchone()
    if not old:
        skip.append([qid, "题不存在"])
        continue
    old = old[0] or ""
    new = (FULL.get(qid) or "").strip()
    if not new:
        skip.append([qid, "空答案"])
        continue
    if old.strip() == new:
        skip.append([qid, "已同"])
        continue
    # 搬图：新答案引用的图，从答案卷目录复制进试卷目录
    dstd, dans = os.path.join("data/media", str(std)), os.path.join("data/media", str(ans))
    copied = 0
    for fn in IMG.findall(new):
        root, _ = os.path.splitext(fn)
        if any(os.path.exists(os.path.join(dstd, root + e)) for e in (".png", ".wmf", ".emf")):
            continue
        got = False
        for e in (".png", ".wmf", ".emf"):
            p = os.path.join(dans, root + e)
            if os.path.exists(p):
                got = True
                if WRITE:
                    os.makedirs(dstd, exist_ok=True)
                    q = os.path.join(dstd, root + e)
                    if not os.path.exists(q):
                        shutil.copy2(p, q)
                        copied += 1
        if not got:
            skip.append([qid, "图缺:" + fn])
    plan.append([qid, std, ans, r["seq"], r["判据"], old, new, copied])
    bak.append(dict(qid=qid, std=std, ans=ans, old=old, new=new))

print("候选", len(src), "| 待改", len(plan), "| 弃", len(skip))
for s in skip[:8]:
    print("  弃", s)

if WRITE:
    conn.commit()
with open(r"data\backup\答案覆盖_残缺修正_%s.json" % TS, "w", encoding="utf-8") as f:
    json.dump(bak, f, ensure_ascii=False, indent=1)

if WRITE and plan:
    conn.execute("BEGIN")
    for qid, _, _, _, _, old, new, _ in plan:
        cur.execute("UPDATE questions SET answer=?, has_answer=1 WHERE id=? AND answer=?",
                    (new, qid, old))
    conn.commit()

# 复验
ok = 0
for qid, _, _, _, _, old, new, _ in plan:
    a = cur.execute("SELECT answer FROM questions WHERE id=?", (qid,)).fetchone()
    if a and (a[0] or "").strip() == new:
        ok += 1
print("落库复核，一致 %d / %d" % (ok, len(plan)))

with open(r"data\export\答案覆盖_残缺修正明细.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["题目id", "试卷rid", "答案卷rid", "seq", "判据", "原答案", "覆盖后答案", "搬图数"])
    w.writerows(plan)
with open(r"data\_ansov_skip.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["题目id", "原因"])
    w.writerows(skip)
print("备份 data\\backup\\答案覆盖_残缺修正_%s.json" % TS)
