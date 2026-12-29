# -*- coding: utf-8 -*-
"""把 229 条被覆盖的答案补全为答案卷原文（明细 raw 只存了前 100 字，直接用会截断）
按答案卷 rid 分组重解析，逐题用题干指纹取该题在答案卷里的完整答案。
用法：python tools\_ansov_refull.py [--write]
"""
import os, sys, csv, json, time, sqlite3, shutil, re
ROOT = r"E:\jin\netclass"
os.chdir(ROOT); sys.path.insert(0, ROOT)
import db, parser, answer_carry
IMG = re.compile(r"【IMG:([^】]+)】")
ALT = (".png", ".jpg", ".jpeg", ".wmf", ".emf")
WRITE = "--write" in sys.argv

fix = list(csv.DictReader(open(r"data\export\答案覆盖_残缺修正明细.csv", encoding="utf-8-sig")))
conn = sqlite3.connect(r"data/app.db", timeout=60)
conn.row_factory = sqlite3.Row

by_ans = {}
for x in fix:
    by_ans.setdefault(int(x["答案卷rid"]), []).append(int(x["题目id"]))
print("待补全 %d 条 / %d 个答案卷" % (len(fix), len(by_ans)), flush=True)

plan, miss = [], []
t0 = time.time()
for i, (ans, qids) in enumerate(by_ans.items(), 1):
    rec = dict(db.q1("SELECT * FROM resources WHERE id=?", (ans,)))
    if not rec or not os.path.exists(rec["path"]):
        miss += [[q, "答案卷源文件缺失"] for q in qids]
        continue
    try:
        st, qs, msg, _q = parser.parse_resource(rec)
        idx = answer_carry.index(qs)
    except Exception as e:
        miss += [[q, "解析失败:%s" % str(e)[:40]] for q in qids]
        continue
    full, head = idx
    for qid in qids:
        row = conn.execute("SELECT stem, answer, resource_id FROM questions WHERE id=?", (qid,)).fetchone()
        if not row:
            continue
        cur = (row["answer"] or "").strip()
        new = None
        k = answer_carry.key(row["stem"])
        if k and full.get(k):
            new = full[k][0]
        if not new:
            h, ln = answer_carry.head_of(row["stem"])
            v = head.get(h) if h else None
            if v and abs(v[2] - ln) <= 20:
                new = v[0]
        if not new:
            miss.append([qid, "指纹未命中"])
            continue
        new = new.strip()
        if new == cur:
            continue
        if not (cur.startswith(new) or new.startswith(cur)):
            miss.append([qid, "新旧互不包含"])
            continue
        if len(new) <= len(cur):
            continue
        plan.append([qid, ans, row["resource_id"], cur, new])
    print("  %d/%d 已解析 %s 用时 %.0fs" % (i, len(by_ans), ans, time.time() - t0), flush=True)

print("待更新 %d | 弃 %d" % (len(plan), len(miss)))
for m in miss[:10]:
    print("  弃", m)

# 搬图
if WRITE:
    for qid, ans, std, cur, new in plan:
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

if WRITE and plan:
    with open(r"data\backup\答案覆盖_补全原文_%s.json" % time.strftime("%Y%m%d_%H%M%S"),
              "w", encoding="utf-8") as f:
        json.dump([{"qid": p[0], "old": p[3], "new": p[4]} for p in plan], f, ensure_ascii=False)
    conn.execute("BEGIN")
    for qid, _, _, cur, new in plan:
        conn.execute("UPDATE questions SET answer=? WHERE id=? AND answer=?", (new, qid, cur))
    conn.commit()

ok = 0
for qid, _, _, _, new in plan:
    a = (conn.execute("SELECT answer FROM questions WHERE id=?", (qid,)).fetchone()[0] or "")
    if a.strip() == new:
        ok += 1
print("落库复核 %d / %d" % (ok, len(plan)))
with open(r"data\_ansov_refull.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["题目id", "答案卷rid", "试卷rid", "原", "补全后"])
    w.writerows(plan)
with open(r"data\_ansov_refull_miss.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["题目id", "原因"])
    w.writerows(miss)
