# -*- coding: utf-8 -*-
"""答案图修复落地：可捞的搬图、未闭合的补全或删除、无源的删标记（答案空了就回「待补答案」）
用法：python tools\_ansimg_run.py [--write]
"""
import os, sys, re, csv, json, time, sqlite3, shutil, collections
os.chdir(r"E:\jin\netclass")
IMG = re.compile(r"【IMG:([^】]+)】")
ALT = (".png", ".jpg", ".jpeg", ".wmf", ".emf")
PUNCT = set("，。、；：？！“”‘’（）()《》[]…—·,.;:?\"'" + " -=*_/\\|<>")
WRITE = "--write" in sys.argv

rows = list(csv.DictReader(open(r"data\export\答案图修复_名单.csv", encoding="utf-8-sig")))
conn = sqlite3.connect(r"data/app.db", timeout=60)
st = collections.Counter()
plan = []
for x in rows:
    qid, rid = int(x["题目id"]), int(x["试卷rid"])
    ans = (conn.execute("SELECT answer FROM questions WHERE id=?", (qid,)).fetchone()[0] or "")
    typ = x["类型"]
    if typ == "未闭合":
        cut = ans.rindex("【IMG")
        if x["可补成的文件名"]:
            new = ans[:cut] + "【IMG:%s】" % x["可补成的文件名"]
            st["补全"] += 1
        else:
            new = ans[:cut].rstrip(" ；， ")
            st["删断头"] += 1
        plan.append([qid, rid, typ, ans, new])
        continue
    # 缺图：先搬可捞的，再把无源标记删掉
    new = ans
    changed = False
    for fn in x["缺图清单"].split("|"):
        root = os.path.splitext(fn)[0]
        dstd = os.path.join("data/media", str(rid))
        if any(os.path.exists(os.path.join(dstd, root + e)) for e in ALT):
            continue
        m = re.match(r"p(\d+)_", fn)
        dans = os.path.join("data/media", m.group(1)) if m else None
        got = False
        if dans and os.path.isdir(dans):
            for e in ALT:
                p = os.path.join(dans, root + e)
                if os.path.exists(p):
                    got = True
                    if WRITE:
                        os.makedirs(dstd, exist_ok=True)
                        q = os.path.join(dstd, root + e)
                        if not os.path.exists(q):
                            shutil.copy2(p, q)
                    st["搬图"] += 1
                    break
        if not got:
            new = new.replace("【IMG:%s】" % fn, "")
            changed = True
            st["删无源标记"] += 1
    if changed:
        plan.append([qid, rid, typ, ans, new])

# 答案只剩标点/空 → 回「待补答案」
final = []
for qid, rid, typ, old, new in plan:
    body = new.replace("【IMG:", "").replace("】", "")
    if not body.strip() or all(ch in PUNCT or ch.isspace() for ch in body):
        new = ""
        st["回待补答案"] += 1
    final.append([qid, rid, typ, old, new])

print(dict(st), "| 待改", len(final))
if WRITE and final:
    with open(r"data\backup\答案图修复_%s.json" % time.strftime("%Y%m%d_%H%M%S"), "w",
              encoding="utf-8") as f:
        json.dump([{"qid": q, "rid": r, "type": t, "old": o, "new": n} for q, r, t, o, n in final],
                  f, ensure_ascii=False)
    conn.execute("BEGIN")
    rids = set()
    for qid, rid, typ, old, new in final:
        conn.execute("UPDATE questions SET answer=?, has_answer=? WHERE id=? AND answer=?",
                     (new, 1 if new else 0, qid, old))
        rids.add(rid)
    conn.commit()
    for rid in sorted(rids):
        n = conn.execute("SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1",
                         (rid,)).fetchone()[0]
        conn.execute("UPDATE resources SET answer_count=? WHERE id=?", (n, rid))
    conn.commit()
    print("重算 answer_count 卷数", len(rids))

ok = 0
for qid, rid, typ, old, new in final:
    a = conn.execute("SELECT answer FROM questions WHERE id=?", (qid,)).fetchone()[0] or ""
    if a == new:
        ok += 1
print("落库复核 %d / %d" % (ok, len(final)))

with open(r"data\export\答案图修复_明细.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["题目id", "试卷rid", "类型", "原答案", "修后答案"])
    w.writerows([[q, r, t, o.replace("\n", " "), n.replace("\n", " ")] for q, r, t, o, n in final])
